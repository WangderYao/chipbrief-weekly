# ChipBrief weekly edition

GitHub Actions runs weekly.yml on Mondays at 01:00 UTC (09:00 in Shanghai). It fetches seven industry sites, considers items dated within the last ten days, and selects up to one new article per topic. The read-only job runs Qwen2.5 3B in Ollama on a temporary runner. It requires no API key or local computer. Summaries are machine-generated and can contain errors. Check the linked articles for exact specifications.

To preview an edition, open Actions → ChipBrief weekly → Run workflow with publishing unchecked. Download the edition artifact and review news.json. Select publishing to run a fresh collection and deploy. Publication changes only docs/news.json, retains older entries, and requests a Pages build when the live data differs. Check the workflow logs for unavailable sources and skipped translations.

For editorial corrections, edit docs/news.json, run node check.cjs, and commit to main. Keep stable IDs and original article URLs. Categories 1, 2, 3 denote automotive chips, SiC and packaging/test. Each copy array contains Chinese, English and German versions with headline, lead and two paragraphs. The art field selects a local illustration.

If there is no repository activity for 60 days, GitHub may disable scheduled runs. Re-enable the workflow under Actions if needed.
