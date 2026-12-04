# Safe migration into the existing GitHub repository

This starter contains a snapshot of the files in the ZIP you uploaded at `legacy/original_project/`. It does not inspect your live GitHub remote. Your GitHub repository may contain newer commits or changed files; preserve those first.

## Safest migration sequence (Windows / VS Code)

1. Open your existing cloned repository in VS Code.
2. Confirm you are on the correct repository:
   `git status`
3. Create a backup branch:
   `git switch -c research-safety-pivot`
4. Create a local backup/tag before changing files:
   `git tag before-safety-pivot`
5. Extract this starter ZIP to a separate temporary folder.
6. Copy the starter's new folders/files into your existing repository root:
   `backend/`, `frontend/`, `src/`, `scripts/`, `tests/`, `docs/`, `requirements.txt`, `README.md`, `.gitignore`, `CHANGELOG.md`, `LICENSE_NOTE.md`, `data/sample/`.
   Do NOT copy or replace `.git/`.
7. Compare your existing root files with `legacy/original_project/` copies. If the GitHub/local root files are newer than the uploaded ZIP snapshot, copy the latest versions into `legacy/original_project/` first. Never overwrite newer work with the older archive snapshot.
8. Once verified, remove the old duplicate root-level files so the new package entry points are unambiguous. Archive copies remain under `legacy/original_project/` and Git history remains intact:
   - `api.py`
   - `dashboard.py`
   - `generate_data.py`
   - `train_model.py`
   - `train_models.py`
   - `test_api.py`
   - `DigitalTwinAI.cs`
   Keep the original files in `legacy/original_project/`; do not delete that folder.
9. Install dependencies and verify:
   `pip install -r requirements.txt`
   `python scripts/generate_demo_data.py`
   `pytest -q`
10. Run API/dashboard and video inference using a permitted test clip.
11. Review the diff:
   `git status`
   `git diff --stat`
   `git diff`
12. Commit and push:
   `git add .`
   `git commit -m "Add construction safety computer vision research track"`
   `git push -u origin research-safety-pivot`
13. Open a Pull Request and merge only after reviewing the result.

## Keep / archive / add

- KEEP in history: every original project file and its earlier commits.
- ARCHIVE under `legacy/original_project/`: old model scripts, old API/dashboard, tests, README, Unity C# client.
- ADD as active code: `src/safety_twin/`, `backend/`, `frontend/`, `scripts/`, `tests/`, `docs/`.
- DO NOT commit: private worker footage, `.venv`, downloaded model weights, API keys, generated large videos.

The original Unity C# script calls the old `/predict` endpoint. The new API exposes `/api/v1/context`. They are not compatible until a deliberate adapter/client change is implemented.
