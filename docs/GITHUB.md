# Upload and Reuse

The AI maintains the docs. Uploading requires your explicit approval. You may still need to sign in, create credentials, or confirm actions on a website.

## Upload the Template

Create an empty GitHub repository. Leave the README, license, and .gitignore options unset. You can then send this prompt to the AI.

```text
Upload the current template to my repository [exact repository URL] on branch [branch name].
I approve checking local state, staging and committing these template changes, setting up the target remote, and pushing to that branch.
First check that the two rule files match, review links and diffs, and check for secrets. Preserve existing changes and history.
Use the existing Git repository if there is one. Preserve any unknown remote and avoid force-pushing.
If I need to sign in or do something on a website, tell me the exact steps.
```

To run the commands yourself, review the diff and replace the example URL. Skip setup steps for a repository or remote that already exists.

```powershell
git init -b main
git status --short
git add .
git diff --cached
git commit -m "chore: update agentic coding template"
git remote add origin https://github.com/YOUR_USERNAME/agentic-coding-template.git
git remote -v
git push -u origin main
```

If Git asks for a commit identity, set your real name and commit email for this repository. Follow the sign-in prompt and keep tokens out of commands, URLs, and files. If the remote already exists or has content, check why before proceeding.

After pushing, select **Template repository** under **Settings → General**. Open **Actions** to see the rule consistency check. Set up a ruleset or branch protection separately if you want failing checks to block merges.

## Start a New Project

In the template repository, choose **Use this template → Create a new repository**, then clone the new project.

```powershell
git clone https://github.com/YOUR_USERNAME/my-project.git
Set-Location my-project
git remote -v
```

You can also clone the template into a new folder, rename its `origin` remote to `template`, create an empty repository for the new project, and add a new `origin`. This keeps the template history. Check the target before pushing and keep the existing `.git` directory and history.

Start with the [step-by-step prompts](PROMPTS.md) and ask the AI to update the code and docs for your needs. Projects created from the template receive later changes only if you bring them in.

See GitHub's guides to [uploading local code](https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github), [creating a template repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-template-repository), and [creating a repository from a template](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template).
