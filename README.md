# Recipe upload

A Streamlit app that converts a recipe (pasted text, a link or a photo) into the format used by the recipe repository, draws an illustration for it and opens a pull request with both.

## Recipe rules

Recipes are converted according to `AGENTS.md` in the recipe repository, so the app and the repository always use the same rules. The app reads the file from the repository's default branch (cached for 10 minutes). If GitHub can't be reached, it falls back to the bundled snapshot in `recipe_app/recipe_rules.md`; refresh it by copying the latest `AGENTS.md` over it.

The preview page checks the converted recipe against the main rules, including whether the "At a glance" table is valid, and lists anything that needs fixing before you open the pull request.

## AI models

The sidebar lists the models currently available to your OpenAI API keys. The list is refreshed every hour, or on demand with **Refresh model list**. The best available model is selected by default:

- **Text model** (reading images and links, converting recipes): the flagship tier first (Astra, then Sol, Terra and Luna), newest version within a tier.
- **Image model**: Sunburst before Flare, newest version within a tier.

## Configuration

Environment variable | Purpose
---|---
`OPENAI_API_KEY` | Text models
`OPENAI_API_KEY_IMAGE` | Image models
`GITHUB_ACCESS_TOKEN` | Reading `AGENTS.md` and opening pull requests
`GITHUB_REPO_NAME` | The recipe repository, for example `ewolden/recipierepository`
`RECIPES_FOLDER` | Optional, defaults to `content/post`
`RECIPE_RULES_PATH` | Optional, defaults to `AGENTS.md`

## Running

```sh
uv run streamlit run streamlit_app.py
```
