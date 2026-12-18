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
2. Click **+ → Add marketplace from GitHub** and paste `noisy-pixel/pixel-career-profile-resume` (or https://github.com/noisy-pixel/pixel-career-profile-resume).
3. Install **career-profile**. It's then available in Cowork, chat and Claude Code.
4. Start a new conversation and say: *"Help me build my career profile."*

### Claude Code
```
/plugin marketplace add noisy-pixel/pixel-career-profile-resume
/plugin install career-profile@career-profile
```

### Codex / ChatGPT desktop
The repository includes Codex plugin manifests (`.codex-plugin/plugin.json`, `.agents/plugins/marketplace.json`). This route hasn't been tested yet:
```
codex plugin marketplace add noisy-pixel/pixel-career-profile-resume
codex            # then type /plugins, open the Career Profile tab, install, start a new session
```
If that doesn't work, copy the three folders in `skills/` into `~/.agents/skills/` and restart Codex.

### What your computer needs
- **Python 3.9+** to run the helper scripts (the desktop apps' sandboxes usually have it already).
- **Microsoft Edge, Google Chrome or Chromium** to make PDFs. Edge comes with Windows. Without a browser you still get the HTML, Word and text files; open the HTML and use *Print → Save as PDF*.
- No other installs are needed. Reading old **PDF** resumes needs `pypdf` (`pip install pypdf`), or you can paste the text or share a Word file instead.

## How a typical first week goes
1. **Session 1 (about 30 min):** "Help me with my resume." Share any old resumes. The interview confirms your job history, digs into your best work, and ends with a short list of open questions and hints for where to find the answers (old schedules, pay stubs, a text to a former coworker).
2. **Session 2 (about 20 min):** "Let's fill in the gaps." Answer what you found and go deeper on recent jobs.
3. **Any time after:** paste a job posting. You'll get a fit summary, a few targeted questions, then a resume and cover letter in your `Career Profile/applications/` folder.

## Your profile folder
```
Career Profile/
  profile.md     ← everything about your career, in your words (open it, edit it, it's yours)
  gaps.md        ← questions still open, with hints for finding answers
  stories.md     ← your best work told as short stories (great for interviews too)
  sources/       ← copies of the resumes and documents you shared
  applications/  ← one folder per job: the posting, fit notes, resume and cover letter files
```
Keep this folder private. Don't put it in a shared or public Git repository.

## For maintainers
See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for how the pieces fit, the file formats and how to test changes. After changing a theme, regenerate the screenshots with `python tools/make_screenshots.py` (see [docs/THEMES.md](docs/THEMES.md#updating-these-screenshots)).

## License
MIT. See [LICENSE](LICENSE). The bundled fonts are under the SIL Open Font License; see [FONTS-LICENSE.md](skills/resume-render/assets/fonts/FONTS-LICENSE.md).
