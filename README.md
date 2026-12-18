# Career Profile

A set of AI skills that interviews you about your work history (typing or voice), builds a detailed **career profile** that keeps growing, and then uses it to write a **tailored resume and cover letter** for any job you share. You get a designed PDF, a Word file for job portals, and a plain-text version for forms.

- **It asks, you talk.** One question at a time, in normal conversation. "I don't remember" is fine. It notes the question and brings it back later.
- **Nothing is made up.** Every line on your resume traces back to something you said or a document you shared. A built-in check catches invented numbers and overstated titles.
- **It gets better every time.** New details you share while tailoring for one job are saved to your profile for the next one.
- **Your data stays on your computer**, in a folder you can open and read (`Documents/Career Profile` by default).

## What it makes

Three designs, the same content in each. Every one also comes as an ATS-friendly Word file and plain text.

<table>
  <tr>
    <th>Modern (default)</th>
    <th>Classic</th>
    <th>Compact</th>
  </tr>
  <tr>
    <td><a href="docs/images/themes/modern-jordan-alvarez-resume-p1.png"><img src="docs/images/themes/modern-jordan-alvarez-resume-p1.png" width="270" alt="Modern theme resume"></a></td>
    <td><a href="docs/images/themes/classic-jordan-alvarez-resume-p1.png"><img src="docs/images/themes/classic-jordan-alvarez-resume-p1.png" width="270" alt="Classic theme resume"></a></td>
    <td><a href="docs/images/themes/compact-jordan-alvarez-resume-p1.png"><img src="docs/images/themes/compact-jordan-alvarez-resume-p1.png" width="270" alt="Compact theme resume"></a></td>
  </tr>
</table>

**[See all themes →](docs/THEMES.md)** including two-page executive resumes and matching cover letters. (The people in the samples are invented.)

## What's inside

| Skill | What it does | Say something like |
|---|---|---|
| `career-interview` | Builds and updates your profile through conversation; imports old resumes; runs follow-up rounds on open questions | "Help me with my resume", "Here's my old resume", "Let's fill in the gaps", "I got promoted" |
| `job-tailor` | Reads a job posting, shows how well you fit, asks a few follow-ups, writes the resume and cover letter, and checks both. Without a posting it makes a general resume from your profile | "Here's a job I want to apply for", "Write a cover letter for this", "Am I a fit for this?", "Make me a resume from my profile" |
| `resume-render` | Turns the content into PDF / Word / text in three designs ([Modern, Classic, Compact](docs/THEMES.md)) | "Try the classic look", "Make it one page", "I need a Word version" |

## Install

### Claude Desktop (recommended)
1. Open **Customize → Plugins** (in Cowork).
2. Choose **Add** → **Add marketplace** (some versions show a **+** button and "Add marketplace from GitHub"), and paste `noisy-pixel/pixel-career-profile-resume` (or https://github.com/noisy-pixel/pixel-career-profile-resume).
3. Install **career-profile**. It's then available in Cowork, chat and Claude Code.
4. Turn on **Sync automatically** for the marketplace so you get new versions without thinking about it (see [Updating](#updating)).
5. [Set up a project for your job search](#set-up-a-project-for-your-job-search), then say: *"Help me build my career profile."*

### Claude Code
```
/plugin marketplace add noisy-pixel/pixel-career-profile-resume
/plugin install career-profile@career-profile
```
Then run `/plugin`, open **Marketplaces → career-profile** and turn on auto-update.

### Codex / ChatGPT desktop
The repository includes Codex plugin manifests (`.codex-plugin/plugin.json`, `.agents/plugins/marketplace.json`). Installing this way has been tried and works:
```
codex plugin marketplace add noisy-pixel/pixel-career-profile-resume
codex            # then type /plugins, open the Career Profile tab, install, start a new session
```
If that doesn't work, copy the three folders in `skills/` into `~/.agents/skills/` and restart Codex.

## Set up a project for your job search

Give your job search its own folder and open it as a project. The assistant keeps your profile there, and every new chat in that project picks up where the last one left off.

1. **Make a folder**, for example `Documents/Career Profile`. Keep it out of any shared or synced work folder.
2. **Open it as a project:**
   - **Codex app:** add the folder as a project and start your chats from that project.
   - **Claude Desktop (Cowork):** choose the folder as the one Claude works in when you start a task.
   - **Claude Code:** open a terminal in the folder and run `claude`.
3. **Start a new chat for each session and each job.** Your profile files carry everything forward, so there's no need to keep one long conversation going. A fresh chat is faster and stays focused: "Let's fill in the gaps" one day, "Here's a job I want to apply for" the next.

If the assistant ever says it will keep your profile "in this conversation", tell it: *"Save my profile files in this project folder."*

### What your computer needs
- **Python 3.9+** to run the helper scripts (the desktop apps' sandboxes usually have it already).
- **Microsoft Edge, Google Chrome or Chromium** to make PDFs. Edge comes with Windows. Without a browser you still get the HTML, Word and text files; open the HTML and use *Print → Save as PDF*.
- No other installs are needed. Reading old **PDF** resumes needs `pypdf` (`pip install pypdf`), or you can paste the text or share a Word file instead.

## How a typical first week goes
Each step below is a new chat in your job-search project.

1. **Session 1 (about 30 min):** "Help me with my resume." Share any old resumes. The interview confirms your job history, digs into your best work, and ends with a short list of open questions and hints for where to find the answers (old schedules, pay stubs, a text to a former coworker).
2. **Session 2 (about 20 min):** "Let's fill in the gaps." Answer what you found and go deeper on recent jobs.
3. **Any time after:** paste a job posting. You'll get a fit summary, a few targeted questions, then a resume and cover letter in your `Career Profile/applications/` folder.

## Your profile folder
The profile lives in your project folder (or `Documents/Career Profile` if you didn't set one up):
```
Career Profile/
  profile.md     ← everything about your career, in your words (open it, edit it, it's yours)
  gaps.md        ← questions still open, with hints for finding answers
  stories.md     ← your best work told as short stories (great for interviews too)
  sources/       ← copies of the resumes and documents you shared
  applications/  ← one folder per job: the posting, fit notes, resume and cover letter files
```
Keep this folder private. Don't put it in a shared or public Git repository.

## Updating

New versions are listed on the [Releases page](https://github.com/noisy-pixel/pixel-career-profile-resume/releases). Updating never touches your profile folder, and older applications stay as they were. To restyle one, say *"Re-render my last resume."*

Plugins from GitHub marketplaces like this one don't update automatically unless you turn that on:

- **Claude Desktop (Cowork):** Customize → Plugins → the career-profile marketplace → **Check for updates**. Or turn on **Sync automatically** once. New versions load the next time you start a task.
- **Claude Code:** `/plugin` → **Installed** → career-profile → **Update now**, or run `claude plugin update career-profile@career-profile`. Then run `/reload-plugins` or start a new session. To make it automatic: `/plugin` → **Marketplaces** → career-profile → turn on auto-update.
- **Codex:** run `codex plugin marketplace upgrade`, or press **Ctrl+U** on the marketplace tab in `/plugins`, then start a new chat. If the new version doesn't show up, uninstall career-profile and install it again from `/plugins`. This update path hasn't been tested yet.

## For maintainers
See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for how the pieces fit, the file formats and how to test changes. After changing a theme, regenerate the screenshots with `python tools/make_screenshots.py` (see [docs/THEMES.md](docs/THEMES.md#updating-these-screenshots)). Changes go through pull requests with Conventional Commit messages, and release-please handles versions and releases; see [CONTRIBUTING.md](CONTRIBUTING.md). History is in [CHANGELOG.md](CHANGELOG.md).

## License
MIT. See [LICENSE](LICENSE). The bundled fonts are under the SIL Open Font License; see [FONTS-LICENSE.md](skills/resume-render/assets/fonts/FONTS-LICENSE.md).
