# Blog Migration Tool V13

A browser-based Streamlit app that generates one WordPress WXR XML for import into Toggle.

## Workflows

1. **Scan a website:** existing V8 workflow; scan a source blog and create a combined posts-and-media XML. Shared adjustable limit: 1–1,500 posts and media records each, default 100.
2. **Upload & Reformat XML:** upload an existing WordPress WXR XML export, reformat post HTML to remove inline styling, classes and source-specific attributes, normalize supported WordPress image-proxy URLs, deduplicate equivalent attachment URLs, and preserve original post metadata and featured-image attachment IDs. Shared adjustable limit: 1–1,500 posts and media records each, default 100; 30 MB XML upload.

## Deploy

Replace the files in the existing GitHub repository with the contents of the ZIP. Streamlit Community Cloud should redeploy automatically. `app.py` is the entry point.

## Important limitations

- XML contains media URL references, **not image binaries**. Keep the source website available until Toggle finishes fetching media.
- Toggle's media-import behavior and featured-image handling must be verified in a test import.
- This formatter does not download or host media, rewrite external website links, infer missing featured images, or alter post copy and heading hierarchy.
- Malformed or non-WXR XML is rejected. Files exceeding configured limits are rejected rather than silently truncated.

## V13 formatting update
Both workflows use content_format.py for HTML cleanup. XML uploads additionally restore missing paragraphs from blank-line-separated raw content, preserving existing block markup. WordPress shortcodes and dynamic blocks are not executed. Deploy all Python files, including the new content_format.py.

## V13.0.0
Replace all application source files together, including new validation.py. Reboot the Streamlit app and verify the visible version is 13.0.0. Both export paths now require formatting validation before download. Upload results are invalidated when the source file or selected limit changes. The startup self-test blocks use if paragraph conversion fails. Run `python -m unittest discover -s tests -v` for synthetic regression checks. The actual client XML was tested locally but is not bundled to avoid distributing client data. Live Toggle import and Streamlit deployment remain unverified.
