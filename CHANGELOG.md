# Changelog

## [0.2.1](https://github.com/noisy-pixel/pixel-career-profile-resume/compare/v0.2.0...v0.2.1) (2026-12-18)


### Fixes

* keep the profile in the project folder so new chats find it ([216b462](https://github.com/noisy-pixel/pixel-career-profile-resume/commit/216b462bce6edf0200d7d6d3ebe4250611fa7961))
* keep the profile in the project folder; add update docs and release-please ([cde3b7b](https://github.com/noisy-pixel/pixel-career-profile-resume/commit/cde3b7b1ffa3b318215a17ff45f8d2d36d20c26e))


### Documentation

* explain project setup and how to update the plugin ([176abf4](https://github.com/noisy-pixel/pixel-career-profile-resume/commit/176abf4490a4a70d8112080b430ac5e65597f9bf))
* merge pull requests with a merge commit ([109b997](https://github.com/noisy-pixel/pixel-career-profile-resume/commit/109b9977d1e1e38a78add3ce8e7648b17f148d2e))

## [0.2.0](https://github.com/noisy-pixel/pixel-career-profile-resume/compare/v0.1.0...v0.2.0) (2026-12-18)

### Features

* New Modern theme (default): tinted header card, strength cards, experience timeline with date pills, skill chips, two-column education and certifications.
* Compact is now the previous Modern design; the left-rail Compact layout is removed.
* Classic: left-aligned summary, one "Label: text" row per strength, slightly larger type.
* Section headings, strength labels and skill-group labels render in Title Case in PDF, DOCX and TXT.
* Multi-page resumes: headings stay with their content, and pages 2+ show "Name · Page N of M".
* `--accent` also recolors the theme's light tints.

### Fixes

* PDF text order: bullets were written after everything else on the page, so ATS parsers reading the PDF saw them out of order.
* Headless Edge/Chrome silently wrote no PDF when the output folder was a relative path.

### Documentation

* Themes page with screenshots of every theme, short and long samples, and matching cover letters.

## [0.1.0](https://github.com/noisy-pixel/pixel-career-profile-resume/releases/tag/v0.1.0) (2026-12-17)

### Features

* First release: career-interview, job-tailor and resume-render skills sharing one local profile folder.
