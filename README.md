
## Conceptual Knowledge about GIT (15 mins)

### What is GIT?

Review this [video](https://youtu.be/2ReR1YJrNOM) in class.

Check-in with learners for a short Q&A about the video.

---


### The difference between FORK and CLONE

<img src="./assets/clone-vs-fork.png" />

When you fork, you are copying someone else's remote repository to your remote repository.

When you clone, you are copying a remote repository to your local machine (laptop).

---

## Part 2 - Push Changes. (20 mins)

Follow these steps to try making changes and push them to the remote repository. 

Step 1: Create a new file `test.txt` in the cloned repository (folder). 

Step 2: Open the file and simply type "testing 123" in it.

Step 3: Open up the Terminal and ensure that you are in the directory of the cloned repository (folder) by using `pwd` command.

Step 4: Stage the changed file by typing `git add .`

Step 5: Commit it with a simple message `git commit -m "made changes"`.

Step 6: Push the committed change to remote repository `git push origin main`.

Step 7: Visit your remote repository at github.com to see the changes.

The remote repository URL is `https://github.com/<your username>/3m-data-assignment-1.1`.


---

## Uploading the project (including `configs/assets/`) through GitHub's web UI

If you are on a locked-down laptop and cannot drag-and-drop folders, you can still upload the full project structure—nested directories and all—directly in GitHub:

1. **Create the destination repository** in your GitHub account (leave it empty—no README/license/.gitignore).
2. From your local copy (or this workspace), **zip the project** so folder structure is preserved:
   ```bash
   cd /workspace/3m-data-assignment-1.1
   zip -r project-upload.zip .
   ```
   This produces `project-upload.zip` containing `configs/assets/` and all other directories.
3. In GitHub, open your repository, click **Add file → Upload files**, and upload `project-upload.zip`.
4. GitHub will unpack the archive and keep the nested folders (e.g., `configs/assets/mag7.yaml`). Scroll to the bottom, add a commit message, and click **Commit changes**.

### Alternative: GitHub Codespaces (no local installs)
1. Open the repository page and click **Code → Create codespace**.
2. In the Codespaces terminal, run `git clone https://github.com/<your-username>/<your-repo>.git` (or use the pre-cloned workspace), copy the project files into the repo directory, then commit and push with `git add -A && git commit -m "add project" && git push`.

Either method avoids drag-and-drop limitations while preserving the full folder tree.
