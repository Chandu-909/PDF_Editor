# PDF Cleaner Pro

PDF Cleaner Pro is an offline-first Windows desktop application for cleaning PDFs while preserving layout, fonts, images, page dimensions, and visual quality.

## Features

- Open PDFs with drag and drop or a file picker
- Show filename, page count, and file size
- Lazy-load page thumbnails for large documents
- Delete selected pages with input such as `5`, `5,7,10`, `5-20`, or `1,4,8-15,22`
- Remove URL, web, internal, external file, and mailto hyperlinks
- Remove comments, highlights, notes, markups, stamps, and popups
- Create timestamped backups before processing
- Save cleaned PDFs with PyMuPDF optimization
- Process work in a background QThread so the UI remains responsive
- Log activity and errors to `logs/app.log`

## Project Architecture

```text
pdf_cleaner/
├── main.py
├── ui/
│   ├── main_window.py
│   ├── preview_widget.py
│   ├── dialogs.py
│   └── styles.py
├── core/
│   ├── pdf_loader.py
│   ├── page_remover.py
│   ├── link_remover.py
│   ├── annotation_remover.py
│   ├── exporter.py
│   └── validator.py
├── services/
│   ├── backup_service.py
│   ├── logger_service.py
│   └── settings_service.py
├── assets/
│   ├── icons/
│   └── themes/
├── output/
├── backups/
├── logs/
├── requirements.txt
├── build_pyinstaller.bat
├── installer.iss
└── README.md
```

## Installation

Install Python 3.12 or later, then install dependencies:

```powershell
cd pdf_cleaner
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Run the application:

```powershell
python main.py
```

Open a PDF by dragging it into the drop area or by clicking **Browse**. Enter pages to delete, choose whether to remove hyperlinks and annotations, choose an output filename, then click **Process PDF**.

## Page Range Examples

```text
5
5,7,10
5-20
1,4,8-15,22
```

The parser validates duplicate pages, malformed ranges, and pages outside the document bounds.

## Build With PyInstaller

From the `pdf_cleaner` directory:

```powershell
pyinstaller ^
--onefile ^
--windowed ^
--name PDFCleanerPro ^
main.py
```

Or run:

```powershell
.\build_pyinstaller.bat
```

The executable is created at:

```text
dist\PDFCleanerPro.exe
```

## Build Windows Installer

Install Inno Setup, build the PyInstaller executable first, then compile:

```text
installer.iss
```

The installer output is:

```text
installer_output\PDFCleanerProSetup.exe
```

## PDF Processing Notes

Hyperlinks are removed with:

```python
links = page.get_links()
for link in links:
    page.delete_link(link)
```

Annotations are removed with:

```python
annot = page.first_annot
while annot:
    annot = page.delete_annot(annot)
```

Cleaned PDFs are saved with:

```python
doc.save(output_path, garbage=4, deflate=True)
```

## Troubleshooting

- **Password-protected PDF**: encrypted PDFs are rejected because the application does not request or store passwords.
- **Corrupted PDF**: try opening the PDF in another reader first. If it cannot open there, repair the source document.
- **Permission denied**: choose an output folder where your Windows user can write, and close any app currently viewing the output PDF.
- **Very large PDF**: close memory-heavy applications and retry. PDF Cleaner Pro keeps thumbnails lazy-loaded and processing off the UI thread, but very large files can still need substantial memory.
- **Installer cannot find EXE**: run the PyInstaller build first so `dist\PDFCleanerPro.exe` exists.

