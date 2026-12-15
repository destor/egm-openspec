# Reading files

The rule: **all of the file, or none of it.** A half-read file looks finished once it is
filed, and nobody notices what is missing.

## By type

| Type | How | Read in full means |
| --- | --- | --- |
| Text, markdown, CSV | Your file tools | Every line, with special characters such as `ä`, `ö` and `€` intact |
| Image | Your image viewing tool, if you have one | All text legible; you can say what any diagram shows |
| PDF | Your file tools, if they can open PDFs | Every page has been read, scanned pages included |
| Word (`.docx`) | Your file tools, or [as a zip archive](#word-and-excel-without-office) | Body, tables, footnotes, headers, footers and text boxes |
| Excel (`.xlsx`) | Your file tools, or [as a zip archive](#word-and-excel-without-office) | Every sheet, hidden ones included, with values matched to their column headings |
| Anything else | Not supported | — |

Before filing, note the size of what you read (pages, sheets with their row counts, or
sections) and check it against the file. Treat the file as **unreadable** when:

- no tool you have opens it, or it is protected by a password;
- output was cut off and you cannot get the rest;
- you see only part of it, such as a PDF whose pages have no text and which you cannot view
  as images;
- it holds something that matters and that you cannot read, such as a picture of a table;
- you cannot tell whether you have everything.

Never guess the content from the file name, the title or the first page.

## When a file cannot be read

Leave it in the inbox and tell the user what failed and what to provide instead:

| File | Ask for |
| --- | --- |
| PDF | The document it was made from, or its text as `.txt` or `.md` |
| Scanned PDF or photo | A sharper image, or the text as `.txt` or `.md` |
| Word, also old `.doc` | Saved as `.txt`, or `.md` if it has tables |
| Excel, also old `.xls` | Each sheet saved as "CSV UTF-8", with the sheet's name as the file name |
| Other | Text, markdown or CSV |

## Word and Excel without Office

`.docx` and `.xlsx` files are zip archives of XML. PowerShell can read them in place without
extracting or installing anything. List the parts, then read the ones you need:

```powershell
Add-Type -AssemblyName System.IO.Compression.FileSystem
$zip = [System.IO.Compression.ZipFile]::OpenRead((Resolve-Path -LiteralPath 'inbox\file.docx').ProviderPath)
$zip.Entries | Select-Object FullName, Length
$reader = New-Object System.IO.StreamReader($zip.GetEntry('word/document.xml').Open())
$reader.ReadToEnd()
$reader.Dispose(); $zip.Dispose()
```

On macOS and Linux: `unzip -l <file>` and `unzip -p <file> word/document.xml`.

- **Word**: `word/document.xml` is the body. Also read `footnotes.xml`, `endnotes.xml`,
  `comments.xml`, `header*.xml` and `footer*.xml` in `word/` when present. `w:del` marks
  deleted text (leave it out) and `w:ins` inserted text. If there are tracked changes or
  comments, tell the user how you treated them. Pictures are in `word/media/`. Some files
  hold tables as plain paragraphs: rebuild the table only if every value clearly belongs to
  its row and column, otherwise the file is unreadable.
- **Excel**: `xl/workbook.xml` names the sheets and marks hidden ones;
  `xl/worksheets/sheet*.xml` holds the cells. A cell with `t="s"` holds an index, counted
  from 0, into `xl/sharedStrings.xml`. `<f>` is a formula and `<v>` its last calculated
  value. Dates are stored as day numbers: use the cell's style in `xl/styles.xml` to tell,
  and if you are not sure whether a number is a date, the file is unreadable.

If the XML is too long to read whole, the file is unreadable: ask for a conversion.

## Windows

- Write documents with your file tools, not with `>`, `Out-File` or `Set-Content`: Windows
  PowerShell 5.1 does not write plain UTF-8 by default. When reading text through it, use
  `Get-Content -Encoding UTF8`.
- Use `-LiteralPath` with file names: `[` and `]` are wildcards otherwise.
- `Move-Item` without `-Force` refuses to overwrite. Never add `-Force`.
- Use `git -c core.quotepath=off` so names with `ä` or `ö` are shown as they are.
- Windows ignores upper and lower case in file names: `Terms.md` and `terms.md` are the same
  file. Keep paths well under 260 characters.
- In markdown links, always use `/`, and write a space as `%20`.
