# Windows installation
Close FIN360 launcher and Power BI normally. First installation only: download exact ZIP filename to Downloads. If a Module 7 folder already exists, back it up before extraction. In CMD:

```bat
python -m zipfile -e "%USERPROFILE%\Downloads\FIN360_Module7_Final_Complete_Project.zip" "C:\FIN360_AI" && call "C:\FIN360_AI\FIN360_Module7_Final\START_FIN360_M7.bat"
```
If missing: `dir "%USERPROFILE%\Downloads\*Module7*"`. Do not reinstall Python. Run installer again from module directory using `python install.py --open` (no re-extraction). Existing nonempty native report and GitHub directories are retained, not replaced. Existing custom key 7 retained. Other modules untouched. Installer creates backup of launcher `modules.local.json` before adding key 7. If modern launcher absent, use OPEN_DASHBOARD.bat; no launcher backend replaced.

After Power BI opens click Home > Refresh, inspect 11 pages, Save As `C:\FIN360_AI\FIN360_Module7_Final\FIN360_Module7_Wealth_Planning.pbix`, export PDF and upload to chat. Open fallback PBIP with `start "" "C:\FIN360_AI\FIN360_PowerBI_Module7\FIN360_Module7_Wealth_Planning.pbip"`.

Dashboard `OPEN_DASHBOARD.bat`; workbook `FIN360_Module7_Final_Master.xlsx`. Local source-only GitHub folder: `C:\FIN360_AI\GitHub_Portfolio\FIN360-AI-Wealth-Management`. No Git push, commit or visibility changes performed automatically. Keep private until data rights/privacy review and actual screenshot upload.

For experiments copy the folder first. Edit config.json, execute pipeline.py, refresh Power BI. Excel and Monte Carlo snapshots reflect default configuration only. `build_workbook.py` is an authoring script using artifact_tool, not required for normal install. If changing schedule lengths or inputs, regenerate with authoring tools and verify. Do not mistake a frozen default reconciliation for verification of altered assumptions.
