# Themes

`resume-render` has three designs. They all use the same content, so switching is one sentence ("try the classic look") or one setting (`meta.theme` in the resume JSON). Each theme is a single design that works for any length: a short history fits on one page, and a long career flows onto more pages with clean breaks and the person's name and page number on page 2 and later.

Every theme also produces the same ATS-friendly Word file and plain-text version. Only the PDF differs.

The people in these samples are invented. Their content is in [docs/samples](samples/). Click any page to see it full size.

## Side by side

<table>
  <tr>
    <th>Modern (default)</th>
    <th>Classic</th>
    <th>Compact</th>
  </tr>
  <tr>
    <td><a href="images/themes/modern-jordan-alvarez-resume-p1.png"><img src="images/themes/modern-jordan-alvarez-resume-p1.png" width="270" alt="Modern theme, one-page resume"></a></td>
    <td><a href="images/themes/classic-jordan-alvarez-resume-p1.png"><img src="images/themes/classic-jordan-alvarez-resume-p1.png" width="270" alt="Classic theme, one-page resume"></a></td>
    <td><a href="images/themes/compact-jordan-alvarez-resume-p1.png"><img src="images/themes/compact-jordan-alvarez-resume-p1.png" width="270" alt="Compact theme, one-page resume"></a></td>
  </tr>
</table>

## Modern

The default. A tinted header card, Core Strengths as cards, a timeline down the work history with dates in pills, and skills as chips. Bright but restrained, with one cobalt accent. **Good for:** most people in operations, logistics, business and tech.

<table>
  <tr>
    <th>Short history · 1 page</th>
    <th colspan="2">Long executive history · 2 pages</th>
  </tr>
  <tr>
    <td><a href="images/themes/modern-jordan-alvarez-resume-p1.png"><img src="images/themes/modern-jordan-alvarez-resume-p1.png" width="270" alt="Modern, short resume"></a></td>
    <td><a href="images/themes/modern-alexandra-brennan-hale-resume-p1.png"><img src="images/themes/modern-alexandra-brennan-hale-resume-p1.png" width="270" alt="Modern, long resume, page 1"></a></td>
    <td><a href="images/themes/modern-alexandra-brennan-hale-resume-p2.png"><img src="images/themes/modern-alexandra-brennan-hale-resume-p2.png" width="270" alt="Modern, long resume, page 2"></a></td>
  </tr>
</table>

<table>
  <tr>
    <th>Cover letter</th>
    <th>Cover letter</th>
  </tr>
  <tr>
    <td><a href="images/themes/modern-jordan-alvarez-cover-letter-p1.png"><img src="images/themes/modern-jordan-alvarez-cover-letter-p1.png" width="270" alt="Modern cover letter"></a></td>
    <td><a href="images/themes/modern-alexandra-brennan-hale-cover-letter-p1.png"><img src="images/themes/modern-alexandra-brennan-hale-cover-letter-p1.png" width="270" alt="Modern cover letter, executive"></a></td>
  </tr>
</table>

## Classic

A centered serif name, navy accent, hairline rules and one "Label: text" line per strength and skill group. Traditional without looking dated. **Good for:** conservative fields such as finance, government, healthcare and legal, and senior leadership.

<table>
  <tr>
    <th>Short history · 1 page</th>
    <th colspan="2">Long executive history · 2 pages</th>
  </tr>
  <tr>
    <td><a href="images/themes/classic-jordan-alvarez-resume-p1.png"><img src="images/themes/classic-jordan-alvarez-resume-p1.png" width="270" alt="Classic, short resume"></a></td>
    <td><a href="images/themes/classic-alexandra-brennan-hale-resume-p1.png"><img src="images/themes/classic-alexandra-brennan-hale-resume-p1.png" width="270" alt="Classic, long resume, page 1"></a></td>
    <td><a href="images/themes/classic-alexandra-brennan-hale-resume-p2.png"><img src="images/themes/classic-alexandra-brennan-hale-resume-p2.png" width="270" alt="Classic, long resume, page 2"></a></td>
  </tr>
</table>

<table>
  <tr>
    <th>Cover letter</th>
    <th>Cover letter</th>
  </tr>
  <tr>
    <td><a href="images/themes/classic-jordan-alvarez-cover-letter-p1.png"><img src="images/themes/classic-jordan-alvarez-cover-letter-p1.png" width="270" alt="Classic cover letter"></a></td>
    <td><a href="images/themes/classic-alexandra-brennan-hale-cover-letter-p1.png"><img src="images/themes/classic-alexandra-brennan-hale-cover-letter-p1.png" width="270" alt="Classic cover letter, executive"></a></td>
  </tr>
</table>

## Compact

Plain and efficient: a geometric name, deep teal accent, rule-line headings and a label column for strengths and skills. It fits the most on a page without feeling crowded. **Good for:** long careers or lots of detail, and anyone who wants a quieter look.

<table>
  <tr>
    <th>Short history · 1 page</th>
    <th colspan="2">Long executive history · 2 pages</th>
  </tr>
  <tr>
    <td><a href="images/themes/compact-jordan-alvarez-resume-p1.png"><img src="images/themes/compact-jordan-alvarez-resume-p1.png" width="270" alt="Compact, short resume"></a></td>
    <td><a href="images/themes/compact-alexandra-brennan-hale-resume-p1.png"><img src="images/themes/compact-alexandra-brennan-hale-resume-p1.png" width="270" alt="Compact, long resume, page 1"></a></td>
    <td><a href="images/themes/compact-alexandra-brennan-hale-resume-p2.png"><img src="images/themes/compact-alexandra-brennan-hale-resume-p2.png" width="270" alt="Compact, long resume, page 2"></a></td>
  </tr>
</table>

<table>
  <tr>
    <th>Cover letter</th>
    <th>Cover letter</th>
  </tr>
  <tr>
    <td><a href="images/themes/compact-jordan-alvarez-cover-letter-p1.png"><img src="images/themes/compact-jordan-alvarez-cover-letter-p1.png" width="270" alt="Compact cover letter"></a></td>
    <td><a href="images/themes/compact-alexandra-brennan-hale-cover-letter-p1.png"><img src="images/themes/compact-alexandra-brennan-hale-cover-letter-p1.png" width="270" alt="Compact cover letter, executive"></a></td>
  </tr>
</table>

## Good to know

- **Content decides the length, not the theme.** If a resume runs long, the skills suggest cuts (older bullets first, then older roles) before touching the design. The page count is shown after every render.
- **Accent color.** Any theme's accent can be changed, for example "use a dark green accent" (or `meta.accent: "#2e5e3a"`).
- **Paper size.** Letter for the US and Canada, A4 everywhere else.
- **Headings** are always shown in Title Case.

## Updating these screenshots

After changing a theme, run:

```
pip install pypdfium2 pillow
python tools/make_screenshots.py
```

It renders every sample in [docs/samples](samples/) with every theme in a temporary folder and rewrites the PNGs in `docs/images/themes/`. Add `--keep out` to also keep the PDFs.
