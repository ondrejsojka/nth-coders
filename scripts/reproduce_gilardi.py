#!/usr/bin/env python3
"""
Reproduction of Gilardi, Alizadeh & Kubli (2023) "ChatGPT outperforms crowd-workers
for text-annotation tasks" (PNAS).

Uses OLMo 3.1 32B Instruct via OpenRouter (or other OpenAI-compatible backends).
"""

import os
import re
import json
import time
import argparse
import random
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock

import pandas as pd
import numpy as np
from sklearn.metrics import classification_report, accuracy_score
from tqdm import tqdm
import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

# ── Paths ──────────────────────────────────────────────────────────────────────
DATAVERSE = Path(__file__).resolve().parents[1] / "external" / "gilardi2023_dataverse"
CHATGPT_DATA = DATAVERSE / "data" / "chatGPT_data"
RESULTS_DIR = Path(__file__).resolve().parents[1] / "results" / "gilardi"
RESULTS_DIR.mkdir(exist_ok=True)

# ── Backend configuration ─────────────────────────────────────────────────────

BACKENDS = {
    "openrouter": {
        "url": "https://openrouter.ai/api/v1/chat/completions",
        "model": "allenai/olmo-3.1-32b-instruct",
        "api_key_env": "OPENROUTER_API_KEY",
        "max_tokens": 32768,
        "temperature": 0.6,
        "top_p": 0.95,
        "timeout": 300,
    },
    "openrouter_think": {
        "url": "https://openrouter.ai/api/v1/chat/completions",
        "model": "allenai/olmo-3.1-32b-instruct",  # swap to think variant if available
        "api_key_env": "OPENROUTER_API_KEY",
        "max_tokens": 32768,
        "temperature": 0.6,
        "top_p": 0.95,
        "timeout": 300,
    },
    "local": {
        "url": "http://127.0.0.1:8000/v1/chat/completions",
        "model": "model",
        "api_key": None,
        "max_tokens": 32768,
        "temperature": 0.6,
        "top_p": 0.95,
        "timeout": 3600,
    },
    "codex_chatgpt": {
        "url": "https://chatgpt.com/backend-api/codex/responses",
        "model": "gpt-5.5",
        "auth_json": str(Path.home() / ".codex" / "auth.json"),
        "max_tokens": 2048,
        "timeout": 300,
        "stream": True,
        "store": False,
    },
}

_active_backend = None
_use_task_specific_guidance = True


def get_backend():
    return _active_backend


def set_use_task_specific_guidance(value: bool):
    global _use_task_specific_guidance
    _use_task_specific_guidance = value


def _load_codex_chatgpt_auth(auth_json_path: str) -> dict:
    """Load Codex CLI ChatGPT auth without printing token material."""
    path = Path(auth_json_path).expanduser()
    try:
        auth = json.loads(path.read_text())
    except FileNotFoundError:
        raise RuntimeError(f"Codex auth file not found: {path}")
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Codex auth file is not valid JSON: {path}") from exc

    tokens = auth.get("tokens") or {}
    access_token = (tokens.get("access_token") or "").strip()
    if not access_token:
        raise RuntimeError(
            f"Codex auth file has no ChatGPT access token: {path}. "
            "Run `codex login` with ChatGPT auth first."
        )
    return {
        "access_token": access_token,
        "account_id": (tokens.get("account_id") or "").strip(),
    }


# ── Codebook / prompt definitions (from Gilardi et al. 2023 SI Appendix) ──────

BACKGROUND_CONTENT_MOD = """\
"Content moderation" refers to the practice of screening and monitoring content \
posted by users on social media sites to determine if the content should be \
published or not, based on specific rules and guidelines. Every time someone posts \
something on a platform like Facebook or Twitter, that piece of content goes through \
a review process ("content moderation") to ensure that it is not illegal, hateful, \
or inappropriate and that it complies with the rules of the site. When that is not \
the case, that piece of content can be removed, flagged, labeled as 'disputed.'

Deciding what should be allowed on social media is not always easy. For example, \
many sites ban child pornography and terrorist content as it is illegal. However, \
things are less clear when it comes to content about the safety of vaccines or \
politics, for example. Even when people agree that some content should be blocked, \
they do not always agree about the best way to do so, how effective it is, and who \
should do it (the government or private companies, human moderators, or artificial \
intelligence)."""

BACKGROUND_POLITICAL = """\
"Political content" refers to any tweets that pertain to politics or government \
policies at the local, national, or international level. This can include tweets \
that discuss political figures, events, or issues, as well as tweets that use \
political language or hashtags. To determine if tweets include political content \
or not, consider several factors, such as the use of political keywords or hashtags, \
the mention of political figures or events, the inclusion of links to news articles \
or other political sources, and the overall tone and sentiment of the tweet, which \
may indicate whether it is conveying a political message or viewpoint."""

TASK_RELEVANCE_CONTENTMOD = """\
For each tweet in the sample, follow these instructions:
1. Carefully read the text of the tweet, paying close attention to details.
2. Classify the tweet as either relevant (1) or irrelevant (0).

Tweets should be coded as RELEVANT when they directly relate to content moderation, \
as defined above. This includes tweets that discuss: social media platforms' content \
moderation rules and practices, governments' regulation of online content moderation, \
and/or mild forms of content moderation like flagging.

Tweets should be coded as IRRELEVANT if they do not refer to content moderation, as \
defined above, or if they are themselves examples of moderated content. This would \
include, for example, a Tweet by Donald Trump that Twitter has labeled as "disputed", \
a tweet claiming that something is false, or a tweet containing sensitive content. \
Such tweets might be subject to content moderation, but are not discussing content \
moderation. Therefore, they should be coded as irrelevant for our purposes."""

TASK_PROBLEM_SOLUTION = """\
Content moderation can be seen from two different perspectives:
- Content moderation can be seen as a PROBLEM; for example, as a restriction of free speech
- Content moderation can be seen as a SOLUTION; for example, as a protection from harmful speech

For each tweet in the sample, follow these instructions:
1. Carefully read the text of the tweet, paying close attention to details.
2. Classify the tweet as describing content moderation as a problem, as a solution, or neither.

Tweets should be classified as describing content moderation as a PROBLEM if they \
emphasize negative effects of content moderation, such as restrictions to free speech, \
or the biases that can emerge from decisions regarding what users are allowed to post.

Tweets should be classified as describing content moderation as a SOLUTION if they \
emphasize positive effects of content moderation, such as protecting users from \
various kinds of harmful content, including hate speech, misinformation, illegal \
adult content, or spam.

Tweets should be classified as describing content moderation as NEUTRAL if they do \
not emphasize possible negative or positive effects of content moderation, for example \
if they simply report on the content moderation activity of social media platforms \
without linking them to potential advantages or disadvantages for users or stakeholders."""

POLICY_FRAMES_DEFINITIONS = """\
The topics are defined as follows:

- ECONOMY: The costs, benefits, or monetary/financial implications of the issue (to an individual, family, community, or to the economy as a whole).
- CAPACITY AND RESOURCES: The lack of or availability of physical, geographical, spatial, human, and financial resources, or the capacity of existing systems and resources to implement or carry out policy goals.
- MORALITY: Any perspective—or policy objective or action (including proposed action) that is compelled by religious doctrine or interpretation, duty, honor, righteousness or any other sense of ethics or social responsibility.
- FAIRNESS AND EQUALITY: Equality or inequality with which laws, punishment, rewards, and resources are applied or distributed among individuals or groups. Also the balance between the rights or interests of one individual or group compared to another individual or group.
- CONSTITUTIONALITY AND JURISPRUDENCE: The constraints imposed on or freedoms granted to individuals, government, and corporations via the Constitution, Bill of Rights and other amendments, or judicial interpretation. This deals specifically with the authority of government to regulate, and the authority of individuals/corporations to act independently of government.
- POLICY PRESCRIPTION AND EVALUATION: Particular policies proposed for addressing an identified problem, and figuring out if certain policies will work, or if existing policies are effective.
- LAW AND ORDER, CRIME AND JUSTICE: Specific policies in practice and their enforcement, incentives, and implications. Includes stories about enforcement and interpretation of laws by individuals and law enforcement, breaking laws, loopholes, fines, sentencing and punishment. Increases or reductions in crime.
- SECURITY AND DEFENSE: Security, threats to security, and protection of one's person, family, in-group, nation, etc. Generally an action or a call to action that can be taken to protect the welfare of a person, group, nation sometimes from a not yet manifested threat.
- HEALTH AND SAFETY: Health care access and effectiveness, illness, disease, sanitation, obesity, mental health effects, prevention of or perpetuation of gun violence, infrastructure and building safety.
- QUALITY OF LIFE: The effects of a policy on individuals' wealth, mobility, access to resources, happiness, social structures, ease of day-to-day routines, quality of community life, etc.
- CULTURAL IDENTITY: The social norms, trends, values and customs constituting culture(s), as they relate to a specific policy issue.
- PUBLIC OPINION: References to general social attitudes, polling and demographic information, as well as implied or actual consequences of diverging from or "getting ahead of" public opinion or polls.
- POLITICAL: Any political considerations surrounding an issue. Issue actions or efforts or stances that are political, such as partisan filibusters, lobbyist involvement, bipartisan efforts, deal-making and vote trading, appealing to one's base, mentions of political maneuvering. Explicit statements that a policy issue is good or bad for a particular political party.
- EXTERNAL REGULATION AND REPUTATION: The United States' external relations with another nation; the external relations of one state with another; or relations between groups. This includes trade agreements and outcomes, comparisons of policy outcomes or desired policy outcomes.
- OTHER: Any topic that does not fit into the above categories."""

TASK_FRAMES_CONTENTMOD = f"""\
Content moderation, as described above, can be linked to various other topics, such as health, crime, or equality.

For each tweet in the sample, follow these instructions:
1. Carefully read the text of the tweet, paying close attention to details.
2. Classify the tweet into one of the topics defined below.

{POLICY_FRAMES_DEFINITIONS}"""

TASK_FRAMES_POLITICAL = f"""\
Political content, as described above, can be linked to various other topics, such as health, crime, or equality.

For each tweet in the sample, follow these instructions:
1. Carefully read the text of the tweet, paying close attention to details.
2. Classify the tweet into one of the topics defined below.

{POLICY_FRAMES_DEFINITIONS}"""

TASK_STANCE = """\
In the context of content moderation, Section 230 is a law in the United States that \
protects websites and other online platforms from being held legally responsible for \
the content posted by their users. This means that if someone posts something illegal \
or harmful on a website, the website itself cannot be sued for allowing it to be \
posted. However, websites can still choose to moderate content and remove anything \
that violates their own policies.

For each tweet in the sample, follow these instructions:
1. Carefully read the text of the tweet, paying close attention to details.
2. Classify the tweet as having a positive stance towards Section 230, a negative \
stance, or a neutral stance."""

TASK_TOPICS = """\
Tweets about content moderation may also discuss other related topics, such as:
1. Section 230, which is a law in the United States that protects websites and other online platforms from being held legally responsible for the content posted by their users (SECTION 230).
2. The decision by many social media platforms, such as Twitter and Facebook, to suspend Donald Trump's account (TRUMP BAN).
3. Requests directed to Twitter's support account or help center (TWITTER SUPPORT).
4. Social media platforms' policies and practices, such as community guidelines or terms of service (PLATFORM POLICIES).
5. Complaints about platform's policy and practices in deplatforming and content moderation or suggestions to suspend particular accounts, or complaints about accounts being suspended or reported (COMPLAINTS).
6. If a text is not about the SECTION 230, COMPLAINTS, TRUMP BAN, TWITTER SUPPORT, and PLATFORM POLICIES, then it should be classified in OTHER class (OTHER).

For each tweet in the sample, follow these instructions:
1. Carefully read the text of the tweet, paying close attention to details.
2. Please classify the following text according to topic (defined by function of the text, author's purpose and form of the text). You can choose from the following classes: SECTION 230, TRUMP BAN, COMPLAINTS, TWITTER SUPPORT, PLATFORM POLICIES, and OTHER"""


# ── Task definitions ──────────────────────────────────────────────────────────

# Maps gold labels to canonical label names
TOPIC_LABEL_MAP = {
    "section 230": "SECTION 230",
    "trump ban": "TRUMP BAN",
    "twitter support": "TWITTER SUPPORT",
    "platform policies": "PLATFORM POLICIES",
    "general complaint": "COMPLAINTS",
    "personal complaint": "COMPLAINTS",
    "other": "OTHER",
}

FRAME_LABEL_MAP = {
    "economic": "ECONOMY",
    "economy": "ECONOMY",
    "capacity and resources": "CAPACITY AND RESOURCES",
    "morality": "MORALITY",
    "fairness and equality": "FAIRNESS AND EQUALITY",
    "constitutionality and jurisprudence": "CONSTITUTIONALITY AND JURISPRUDENCE",
    "constitutionality and jurisprudency": "CONSTITUTIONALITY AND JURISPRUDENCE",
    "policy prescription and evaluation": "POLICY PRESCRIPTION AND EVALUATION",
    "law and order, crime and justice": "LAW AND ORDER, CRIME AND JUSTICE",
    "law and order, crime and justice frames": "LAW AND ORDER, CRIME AND JUSTICE",
    "security and defense": "SECURITY AND DEFENSE",
    "security and defense frames": "SECURITY AND DEFENSE",
    "health and safety": "HEALTH AND SAFETY",
    "quality of life": "QUALITY OF LIFE",
    "cultural identity": "CULTURAL IDENTITY",
    "public opinion": "PUBLIC OPINION",
    "political": "POLITICAL",
    "external regulation and reputation": "EXTERNAL REGULATION AND REPUTATION",
    "other": "OTHER",
}

FRAME_LABELS = [
    "ECONOMY", "CAPACITY AND RESOURCES", "MORALITY", "FAIRNESS AND EQUALITY",
    "CONSTITUTIONALITY AND JURISPRUDENCE", "POLICY PRESCRIPTION AND EVALUATION",
    "LAW AND ORDER, CRIME AND JUSTICE", "SECURITY AND DEFENSE",
    "HEALTH AND SAFETY", "QUALITY OF LIFE", "CULTURAL IDENTITY",
    "PUBLIC OPINION", "POLITICAL", "EXTERNAL REGULATION AND REPUTATION", "OTHER",
]

TOPIC_LABELS = [
    "SECTION 230", "TRUMP BAN", "COMPLAINTS", "TWITTER SUPPORT",
    "PLATFORM POLICIES", "OTHER",
]


def load_task_data(task_name: str):
    """Load data for a given task. Returns list of dicts with 'text' and 'gold_label'."""
    items = []

    if task_name == "relevance":
        df = pd.read_csv(CHATGPT_DATA / "training_data_problem_solution_final.csv")
        for _, row in df.iterrows():
            items.append({
                "text": row["text"],
                "gold_label": "relevant" if row["relevant"] else "irrelevant",
            })

    elif task_name == "problem_solution":
        df = pd.read_csv(CHATGPT_DATA / "training_data_problem_solution_final.csv")
        df = df[df["relevant"] == True]
        for _, row in df.iterrows():
            if row["problem_frame"]:
                label = "problem"
            elif row["solution_frame"]:
                label = "solution"
            else:
                label = "neutral"
            items.append({"text": row["text"], "gold_label": label})

    elif task_name == "topics":
        df = pd.read_csv(CHATGPT_DATA / "training_data_topics_final.csv")
        df = df[df["topic"].notna()]
        for _, row in df.iterrows():
            gold = TOPIC_LABEL_MAP.get(row["topic"].strip().lower())
            if gold:
                items.append({"text": row["text"], "gold_label": gold})

    elif task_name == "frames_contentmod":
        df = pd.read_csv(CHATGPT_DATA / "training_data_topics_final.csv")
        df = df[df["frame"].notna()]
        for _, row in df.iterrows():
            gold = FRAME_LABEL_MAP.get(row["frame"].strip().lower())
            if gold:
                items.append({"text": row["text"], "gold_label": gold})

    elif task_name == "frames_congress":
        df = pd.read_csv(CHATGPT_DATA / "training_data_frames_final.csv")
        df = df[df["frame"].notna()]
        for _, row in df.iterrows():
            gold = FRAME_LABEL_MAP.get(row["frame"].strip().lower())
            if gold:
                items.append({"text": row["text"], "gold_label": gold})

    elif task_name == "stance":
        df = pd.read_excel(CHATGPT_DATA / "training_data_stance_final.xlsx")
        for _, row in df.iterrows():
            if row.get("stance pro") == 1:
                label = "positive"
            elif row.get("stance neutral") == 1:
                label = "neutral"
            elif row.get("satance negative") == 1:
                label = "negative"
            else:
                continue  # no gold label (annotators disagreed)
            items.append({"text": row["text"], "gold_label": label})

    else:
        raise ValueError(f"Unknown task: {task_name}")

    return items


TASK_SPECIFIC_GUIDANCE = {
    "frames_contentmod": """\
When multiple categories seem applicable, choose the most specific and substantive one.
POLITICAL should only be chosen when the text is primarily about political strategy, \
partisan maneuvering, or electoral considerations — not merely because it involves \
politicians or government action on content moderation.""",
    "frames_congress": """\
When multiple categories seem applicable, choose the most specific and substantive one.
POLITICAL should only be chosen when the text is primarily about political strategy, \
partisan maneuvering, or electoral considerations — not merely because it involves \
politicians or legislation.""",
    "problem_solution": """\
Remember: a tweet frames content moderation as a SOLUTION if it describes or endorses \
actions like blocking, reporting, suspending, or removing harmful content or users — \
even if the tweet is brief or informal. A tweet frames it as a PROBLEM if it complains \
about or criticizes such actions. Only choose NEUTRAL if the tweet genuinely does not \
take a stance on whether content moderation is good or bad.""",
    "stance": """\
Many tweets discuss Section 230 in a factual or descriptive way without taking a clear \
stance for or against it. These should be classified as NEUTRAL. Only classify as \
NEGATIVE if the tweet clearly criticizes or argues against Section 230. Only classify \
as POSITIVE if the tweet clearly supports or defends Section 230. If unsure, prefer \
NEUTRAL.""",
}


def make_prompt(task_name: str, text: str, extra_guidance: str = None):
    """Construct (system_message, user_message) for a task."""

    if task_name == "relevance":
        codebook = BACKGROUND_CONTENT_MOD + "\n\n" + TASK_RELEVANCE_CONTENTMOD
        task_instruction = "one of the categories in the instructions (relevant or irrelevant)"
    elif task_name == "problem_solution":
        codebook = BACKGROUND_CONTENT_MOD + "\n\n" + TASK_PROBLEM_SOLUTION
        task_instruction = "one of the categories in the instructions (problem, solution, or neutral)"
    elif task_name == "topics":
        codebook = BACKGROUND_CONTENT_MOD + "\n\n" + TASK_TOPICS
        task_instruction = "one of the topics in the instructions"
    elif task_name in ("frames_contentmod",):
        codebook = BACKGROUND_CONTENT_MOD + "\n\n" + TASK_FRAMES_CONTENTMOD
        task_instruction = "one of the topics in the instructions"
    elif task_name == "frames_congress":
        codebook = BACKGROUND_POLITICAL + "\n\n" + TASK_FRAMES_POLITICAL
        task_instruction = "one of the topics in the instructions"
    elif task_name == "stance":
        codebook = BACKGROUND_CONTENT_MOD + "\n\n" + TASK_STANCE
        task_instruction = "one of the categories in the instructions (positive, negative, or neutral)"
    else:
        raise ValueError(f"Unknown task: {task_name}")

    system_message = codebook

    # Apply built-in task-specific guidance
    task_guidance = TASK_SPECIFIC_GUIDANCE.get(task_name)
    if _use_task_specific_guidance and task_guidance:
        system_message += "\n\n" + task_guidance

    # Apply external extra guidance
    if extra_guidance:
        system_message += "\n\n" + extra_guidance.strip()

    user_message = f"Here's the tweet I picked, please label it as {task_instruction}.\n\n{text}"

    return system_message, user_message


# ── LLM API calling ───────────────────────────────────────────────────────────

def _call_codex_chatgpt(system_message: str, user_message: str) -> str:
    """Call Codex's ChatGPT-plan Responses backend and return output text."""
    backend = get_backend()
    auth = _load_codex_chatgpt_auth(backend["auth_json"])
    headers = {
        "Accept": "text/event-stream",
        "Authorization": f"Bearer {auth['access_token']}",
        "Content-Type": "application/json",
        "User-Agent": "codebookss-gilardi-codex-chatgpt",
    }
    if auth["account_id"]:
        headers["ChatGPT-Account-ID"] = auth["account_id"]

    payload = {
        "model": backend["model"],
        "instructions": system_message,
        "input": [
            {
                "type": "message",
                "role": "user",
                "content": user_message,
            }
        ],
        "stream": True,
        "store": False,
    }
    text_parts = []
    with requests.post(
        backend["url"],
        json=payload,
        headers=headers,
        timeout=backend["timeout"],
        stream=True,
    ) as resp:
        resp.raise_for_status()
        for raw_line in resp.iter_lines():
            if not raw_line:
                continue
            line = raw_line.decode("utf-8", errors="replace")
            if not line.startswith("data: "):
                continue
            data = line[6:]
            if data == "[DONE]":
                break
            try:
                event = json.loads(data)
            except json.JSONDecodeError:
                continue

            event_type = event.get("type")
            if event_type == "response.output_text.delta":
                text_parts.append(event.get("delta", ""))
            elif event_type == "response.output_text.done" and not text_parts:
                text_parts.append(event.get("text", ""))
            elif event_type == "response.completed":
                break

    return "".join(text_parts)


def call_llm(system_message: str, user_message: str) -> str:
    """Call the configured Chat Completions API and return the content string."""
    backend = get_backend()
    if backend.get("type") == "codex_chatgpt":
        for attempt in range(3):
            try:
                return _call_codex_chatgpt(system_message, user_message)
            except requests.exceptions.Timeout:
                print(f"  [timeout on attempt {attempt+1}/3]")
                if attempt < 2:
                    time.sleep(5)
                else:
                    return ""
            except requests.exceptions.HTTPError as e:
                status = e.response.status_code if e.response is not None else "?"
                body = ""
                try:
                    body = e.response.text[:300]
                except Exception:
                    pass
                print(f"  [HTTP {status} on attempt {attempt+1}/3: {body}]")
                if status == 429:
                    time.sleep(30 * (attempt + 1))
                elif attempt < 2:
                    time.sleep(2 ** attempt)
                else:
                    return ""
            except Exception as e:
                print(f"  [error on attempt {attempt+1}/3: {e}]")
                if attempt < 2:
                    time.sleep(2 ** attempt)
                else:
                    return ""

    headers = {"Content-Type": "application/json"}
    api_key = backend.get("api_key")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": backend["model"],
        "messages": [
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message},
        ],
        "max_tokens": backend["max_tokens"],
        "temperature": backend.get("temperature", 0.6),
    }
    if "top_p" in backend:
        payload["top_p"] = backend["top_p"]

    timeout = backend["timeout"]

    for attempt in range(3):
        try:
            resp = requests.post(backend["url"], json=payload, headers=headers, timeout=timeout)
            resp.raise_for_status()
            data = resp.json()
            msg = data["choices"][0]["message"]
            content = msg.get("content", "") or ""
            # For think models: if content is empty, try reasoning field
            if not content:
                content = msg.get("reasoning", "") or msg.get("reasoning_content", "") or ""
            return content
        except requests.exceptions.Timeout:
            print(f"  [timeout on attempt {attempt+1}/3]")
            if attempt < 2:
                time.sleep(5)
            else:
                return ""
        except requests.exceptions.HTTPError as e:
            status = e.response.status_code if e.response is not None else "?"
            body = ""
            try:
                body = e.response.text[:300]
            except Exception:
                pass
            print(f"  [HTTP {status} on attempt {attempt+1}/3: {body}]")
            if status == 429:
                time.sleep(10 * (attempt + 1))
            elif attempt < 2:
                time.sleep(2 ** attempt)
            else:
                return ""
        except Exception as e:
            print(f"  [error on attempt {attempt+1}/3: {e}]")
            if attempt < 2:
                time.sleep(2 ** attempt)
            else:
                return ""


# ── Answer parsing ────────────────────────────────────────────────────────────

def parse_answer(raw: str, task_name: str) -> str:
    """Extract a valid label from the model's raw text output."""
    if not raw:
        return None

    raw_clean = raw.strip()

    # Check for structured "ANSWER: label" format first
    answer_match = re.search(r'ANSWER:\s*(.+)', raw_clean, re.IGNORECASE)
    if answer_match:
        raw_clean = answer_match.group(1).strip()

    if task_name == "relevance":
        low = raw_clean.lower()
        # Check for explicit 1/0
        if re.search(r'\b1\b', raw_clean) and not re.search(r'\b0\b', raw_clean):
            return "relevant"
        if re.search(r'\b0\b', raw_clean) and not re.search(r'\b1\b', raw_clean):
            return "irrelevant"
        if "irrelevant" in low:
            return "irrelevant"
        if "relevant" in low:
            return "relevant"
        return None

    elif task_name == "problem_solution":
        low = raw_clean.lower()
        if "problem" in low and "solution" not in low:
            return "problem"
        if "solution" in low and "problem" not in low:
            return "solution"
        if "neutral" in low or "neither" in low:
            return "neutral"
        # If both mentioned, look for the final answer
        if "problem" in low and "solution" in low:
            # Take the last mentioned
            p_pos = low.rfind("problem")
            s_pos = low.rfind("solution")
            n_pos = low.rfind("neutral")
            positions = {"problem": p_pos, "solution": s_pos, "neutral": n_pos}
            positions = {k: v for k, v in positions.items() if v >= 0}
            if positions:
                return max(positions, key=positions.get)
        return None

    elif task_name == "topics":
        upper = raw_clean.upper()
        # Check in order of specificity
        for label in ["SECTION 230", "TRUMP BAN", "TWITTER SUPPORT",
                       "PLATFORM POLICIES", "COMPLAINTS"]:
            if label in upper:
                return label
        if "OTHER" in upper:
            return "OTHER"
        return None

    elif task_name in ("frames_contentmod", "frames_congress"):
        upper = raw_clean.upper()
        # Try matching frame labels (longest first to avoid partial matches)
        for label in sorted(FRAME_LABELS, key=len, reverse=True):
            if label in upper:
                return label
        return None

    elif task_name == "stance":
        low = raw_clean.lower()
        if "positive" in low and "negative" not in low:
            return "positive"
        if "negative" in low and "positive" not in low:
            return "negative"
        if "neutral" in low:
            return "neutral"
        # Fallback: check for pro/contra/against
        if re.search(r'\bpro\b', low) or "in favor" in low:
            return "positive"
        if re.search(r'\b(contra|against|repeal)\b', low):
            return "negative"
        if "positive" in low and "negative" in low:
            # Take last mentioned
            p = low.rfind("positive")
            n = low.rfind("negative")
            return "positive" if p > n else "negative"
        return None

    return None


# ── Cache management ──────────────────────────────────────────────────────────

_cache_lock = Lock()


def _cache_path(task_name: str, tag: str) -> Path:
    backend = get_backend()
    backend_tag = backend.get("tag", "local")
    return RESULTS_DIR / f"cache_{backend_tag}_{task_name}_{tag}.jsonl"


def _load_cache(path: Path) -> dict:
    cache = {}
    if path.exists():
        with open(path, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                cache[rec["idx"]] = rec["raw_answer"]
    return cache


def _append_cache(path: Path, idx: int, raw_answer: str):
    with _cache_lock:
        rec = {"idx": idx, "raw_answer": raw_answer}
        with open(path, "a") as f:
            f.write(json.dumps(rec) + "\n")


# ── Zero-shot experiment ──────────────────────────────────────────────────────

def run_task(
    task_name: str,
    tag: str = "base",
    max_workers: int = 4,
    only_indices: list = None,
    extra_guidance: str = None,
):
    """Run a classification task, return results dict."""
    items = load_task_data(task_name)

    if only_indices is not None:
        eval_indices = sorted({i for i in only_indices if 0 <= i < len(items)})
    else:
        eval_indices = list(range(len(items)))

    eval_index_set = set(eval_indices)

    # Build messages
    message_pairs = {}
    for i in eval_indices:
        sys_msg, usr_msg = make_prompt(task_name, items[i]["text"], extra_guidance)
        message_pairs[i] = (sys_msg, usr_msg)

    # Load cache
    cache_file = _cache_path(task_name, tag)
    cache = _load_cache(cache_file)
    raw_answers = {idx: ans for idx, ans in cache.items() if idx in eval_index_set}

    # Find uncached
    to_process = [i for i in eval_indices if raw_answers.get(i) is None]
    print(f"  {task_name}/{tag}: {len(eval_indices)} eval, {len(to_process)} to process, {len(raw_answers)} cached")

    if to_process:
        pbar = tqdm(total=len(to_process), desc=f"{task_name}/{tag}")
        start_time = time.time()
        completed = [0]

        def _process(idx):
            sys_msg, usr_msg = message_pairs[idx]
            t0 = time.time()
            content = call_llm(sys_msg, usr_msg)
            elapsed = time.time() - t0
            return idx, content, elapsed

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {executor.submit(_process, i): i for i in to_process}
            for future in as_completed(futures):
                idx, content, call_time = future.result()
                raw_answers[idx] = content
                _append_cache(cache_file, idx, content)
                completed[0] += 1
                pbar.update(1)
                if completed[0] % 10 == 0:
                    elapsed_total = time.time() - start_time
                    rate = completed[0] / elapsed_total * 3600
                    remaining = (len(to_process) - completed[0]) / (rate / 3600) if rate > 0 else 0
                    print(f"  [{completed[0]}/{len(to_process)}] last={call_time:.1f}s, rate={rate:.0f}/hr, ETA={remaining/60:.0f}min")
        pbar.close()

    # Parse and evaluate
    gold_labels = [items[i]["gold_label"] for i in eval_indices]
    raw_list = [raw_answers.get(i, "") for i in eval_indices]
    parsed = [parse_answer(raw, task_name) for raw in raw_list]

    # Handle unparseable: map to "UNPARSED"
    parsed_clean = [p if p is not None else "UNPARSED" for p in parsed]

    accuracy = accuracy_score(gold_labels, parsed_clean)
    legal_rate = sum(1 for p in parsed if p is not None) / len(parsed) if parsed else 0.0
    report = classification_report(gold_labels, parsed_clean, zero_division=0)

    return {
        "task": task_name,
        "tag": tag,
        "n_total": len(eval_indices),
        "accuracy": accuracy,
        "legal_label_rate": legal_rate,
        "classification_report": report,
        "pred_distribution": dict(Counter(parsed_clean)),
        "true_distribution": dict(Counter(gold_labels)),
        "raw_answers": raw_list,
        "parsed_answers": parsed_clean,
        "true_labels": gold_labels,
        "indices": eval_indices,
        "extra_guidance": extra_guidance,
    }


# ── Report generation ─────────────────────────────────────────────────────────

CHATGPT_BASELINES = {
    # task_name: {metric: value} — ChatGPT temp=0.2 accuracy from the paper
    "relevance": {"chatgpt_t1": 72.75, "chatgpt_t02": 70.25},
    "problem_solution": {"chatgpt_t1": 56.50, "chatgpt_t02": 57.00},
    "topics": {"chatgpt_t1": 60.90, "chatgpt_t02": 61.80},
    "frames_contentmod": {"chatgpt_t1": 37.85, "chatgpt_t02": 38.25},
    "frames_congress": {"chatgpt_t1": 58.35, "chatgpt_t02": 58.45},
    "stance": {"chatgpt_t1": 76.75, "chatgpt_t02": 78.65},
}

TASK_DISPLAY_NAMES = {
    "relevance": "Relevance (Content Mod.)",
    "problem_solution": "Frames I (Problem/Solution)",
    "topics": "Topics (6 classes)",
    "frames_contentmod": "Frames II (Content Mod., 14 classes)",
    "frames_congress": "Frames II (US Congress, 14 classes)",
    "stance": "Stance (Section 230)",
}


def generate_report(results: list, backend_name: str = "openrouter"):
    backend = get_backend()
    model_name = backend["model"]

    lines = []
    lines.append("# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers")
    lines.append("")
    lines.append(f"**Date:** {time.strftime('%Y-%m-%d %H:%M')}")
    lines.append(f"**Model:** `{model_name}`")
    lines.append(f"**Backend:** {backend_name} (`{backend['url']}`)")
    lines.append(f"**Temperature:** {backend.get('temperature', 0.6)}, **top_p:** {backend.get('top_p', 'N/A')}")
    lines.append("")

    # Summary table
    lines.append("## Accuracy Comparison (cf. Figure 1)")
    lines.append("")
    lines.append(f"| Task | N | {model_name} | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |")
    lines.append("|------|--:|------------:|-------------:|----------------:|----------:|")

    for r in results:
        task = r["task"]
        display = TASK_DISPLAY_NAMES.get(task, task)
        baselines = CHATGPT_BASELINES.get(task, {})
        ct1 = baselines.get("chatgpt_t1", "—")
        ct02 = baselines.get("chatgpt_t02", "—")
        ct1_str = f"{ct1:.1f}%" if isinstance(ct1, float) else ct1
        ct02_str = f"{ct02:.1f}%" if isinstance(ct02, float) else ct02
        tag_suffix = f" ({r['tag']})" if r["tag"] != "base" else ""
        lines.append(
            f"| {display}{tag_suffix} | {r['n_total']} | **{r['accuracy']*100:.1f}%** | {ct1_str} | {ct02_str} | {r['legal_label_rate']:.0%} |"
        )
    lines.append("")

    # Per-task reports
    lines.append("## Per-Task Classification Reports")
    lines.append("")
    for r in results:
        display = TASK_DISPLAY_NAMES.get(r["task"], r["task"])
        tag_suffix = f" ({r['tag']})" if r["tag"] != "base" else ""
        lines.append(f"### {display}{tag_suffix}")
        lines.append("")
        lines.append("```")
        lines.append(r["classification_report"])
        lines.append("```")
        lines.append("")

    # Label distributions
    lines.append("## Label Distribution Analysis")
    lines.append("")
    for r in results:
        if r["tag"] != "base":
            continue
        display = TASK_DISPLAY_NAMES.get(r["task"], r["task"])
        lines.append(f"### {display}")
        lines.append("")
        all_labels = sorted(set(list(r["true_distribution"].keys()) + list(r["pred_distribution"].keys())))
        lines.append("| Label | True | Predicted | Diff |")
        lines.append("|-------|-----:|----------:|-----:|")
        for lbl in all_labels:
            t = r["true_distribution"].get(lbl, 0)
            p = r["pred_distribution"].get(lbl, 0)
            lines.append(f"| {lbl} | {t} | {p} | {p - t:+d} |")
        lines.append("")

    return "\n".join(lines)


# ── Main ──────────────────────────────────────────────────────────────────────

ALL_TASKS = [
    "relevance", "problem_solution", "topics",
    "frames_contentmod", "frames_congress", "stance",
]


def main():
    global _active_backend

    parser = argparse.ArgumentParser(description="Reproduce Gilardi et al. (2023) annotation experiments")
    parser.add_argument("--tasks", default=",".join(ALL_TASKS),
                        help="Comma-separated task names")
    parser.add_argument("--max-workers", type=int, default=4, help="Concurrent API calls")
    parser.add_argument("--output", default="results/gilardi/reproduction_results.md",
                        help="Output markdown file")
    parser.add_argument("--backend", default="openrouter", choices=list(BACKENDS.keys()),
                        help="API backend to use")
    parser.add_argument("--tag", default="base",
                        help="Tag for this run (affects cache filename)")
    parser.add_argument("--sample-size", type=int, default=0,
                        help="If >0, sample this many indices per task")
    parser.add_argument("--sample-seed", type=int, default=42,
                        help="Random seed for sampling")
    parser.add_argument("--extra-guidance-file", default="",
                        help="Optional text file with additional guidance")
    parser.add_argument("--indices-json", default="",
                        help="Optional JSON mapping task names to explicit item indices")
    parser.add_argument("--no-task-guidance", action="store_true",
                        help="Disable built-in task-specific guidance and use only the original task codebook plus extra guidance")
    parser.add_argument("--temperature", type=float, default=None,
                        help="Override temperature")
    parser.add_argument("--top-p", type=float, default=None,
                        help="Override top_p")
    parser.add_argument("--max-tokens", type=int, default=0,
                        help="Override max_tokens if >0")
    parser.add_argument("--model", default="",
                        help="Override model name")
    args = parser.parse_args()

    # Configure backend
    backend_cfg = dict(BACKENDS[args.backend])
    backend_cfg["tag"] = args.backend
    backend_cfg["type"] = args.backend
    if "api_key_env" in backend_cfg:
        key = os.environ.get(backend_cfg["api_key_env"], "")
        if not key:
            print(f"ERROR: {backend_cfg['api_key_env']} not set in environment or .env file")
            return
        backend_cfg["api_key"] = key
    if args.temperature is not None:
        backend_cfg["temperature"] = args.temperature
    if args.top_p is not None:
        backend_cfg["top_p"] = args.top_p
    if args.max_tokens > 0:
        backend_cfg["max_tokens"] = args.max_tokens
    if args.model:
        backend_cfg["model"] = args.model
    if args.backend == "codex_chatgpt" and args.max_workers == parser.get_default("max_workers"):
        args.max_workers = 1
        print("Using max_workers=1 for codex_chatgpt backend")
    _active_backend = backend_cfg
    set_use_task_specific_guidance(not args.no_task_guidance)

    print(f"Backend: {args.backend} ({backend_cfg['url']})")
    print(f"Model: {backend_cfg['model']}")
    print(f"Temperature: {backend_cfg.get('temperature')}, top_p: {backend_cfg.get('top_p')}")

    tasks = [t.strip() for t in args.tasks.split(",")]
    extra_guidance = Path(args.extra_guidance_file).read_text().strip() if args.extra_guidance_file else None
    explicit_indices = {}
    if args.indices_json:
        explicit_indices = json.loads(Path(args.indices_json).read_text())

    all_results = []

    for task_name in tasks:
        print(f"\n{'='*60}")
        print(f"Running: {task_name}")
        print(f"{'='*60}")
        try:
            items = load_task_data(task_name)
            n_items = len(items)
            only_indices = None

            if task_name in explicit_indices:
                only_indices = sorted({int(i) for i in explicit_indices[task_name] if 0 <= int(i) < n_items})
                print(f"  using {len(only_indices)} explicit indices from {args.indices_json}")
            elif args.sample_size > 0 and n_items > args.sample_size:
                rng = random.Random(args.sample_seed)
                only_indices = sorted(rng.sample(range(n_items), args.sample_size))
                print(f"  sampled {len(only_indices)} of {n_items} items (seed={args.sample_seed})")

            result = run_task(
                task_name=task_name,
                tag=args.tag,
                max_workers=args.max_workers,
                only_indices=only_indices,
                extra_guidance=extra_guidance,
            )
            all_results.append(result)
            print(f"  → Accuracy={result['accuracy']*100:.1f}%, Legal rate={result['legal_label_rate']:.0%}")

        except Exception as e:
            import traceback
            print(f"  → ERROR: {e}")
            traceback.print_exc()

        # Write partial report
        if all_results:
            report = generate_report(all_results, backend_name=args.backend)
            output_path = Path(args.output)
            output_path.parent.mkdir(exist_ok=True)
            output_path.write_text(report)
            print(f"  (report updated: {output_path})")

    # Final report
    if all_results:
        report = generate_report(all_results, backend_name=args.backend)
        output_path = Path(args.output)
        output_path.write_text(report)
        print(f"\nFinal report written to {output_path}")


if __name__ == "__main__":
    main()
