# External Inputs

This directory is intentionally ignored by git. Put third-party data dumps and replication archives here before running the scripts.

Expected local layout:

| Local path | Source |
| --- | --- |
| `external/dataverse_files/` | Halterman and Keith, "Codebook LLMs: Evaluating LLMs as Measurement Tools for Political Science Concepts", replication data, Harvard Dataverse DOI `10.7910/DVN/NUWHQP`. |
| `external/gilardi2023_dataverse/` | Gilardi, Alizadeh, and Kubli, "ChatGPT outperforms crowd-workers for text-annotation tasks", Harvard Dataverse DOI `10.7910/DVN/PQYF6M`. |
| `external/mullerproksch2024_dataverse/` | Muller and Proksch, "Nostalgia in European Party Politics: A Text-Based Measurement Approach", replication data DOI `10.7910/DVN/W8VGJF`. |
| `external/polnos2023/` | Muller and Proksch, "PolNos: Political Nostalgia in Party Manifestos", Harvard Dataverse DOI `10.7910/DVN/L198GI`, if PolNos-specific checks are needed. |
| `external/mbic/10547907.zip` | MBIC data from Zenodo record `10.5281/zenodo.4474336`; the script expects the zip to contain `labeled_dataset.xlsx`, `annotations.xlsx`, and `annotators.csv`. |
| `external/cap_data/` | Comparative Agendas Project / NYT front-page files used by `scripts/experiment_cap.py`. Preserve the filenames from the attic copy: `US-Media-NYTimes_front_page_19.3.csv`, `Boydstun_NYT_FrontPage_Dataset_1996-2006_0_PAP2014_recoding_wmanual_full.csv`, and `NYT_Front_Page_Policy_Agendas_Codebook_Updated_with_new_CAP_Codes.pdf`. |

Do not commit these downloads. The scripts and result summaries in this repository are the committed part of the replication package; raw source archives belong here.
