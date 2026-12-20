# Ranobes Latest RSS for Beaky News

This repository generates an RSS 2.0 feed from the Ranobes Updates listing.

## Setup
1. Create a **public** GitHub repository and upload these files to its `main` branch.
2. In **Settings → Pages**, set Build and deployment to **Deploy from a branch**, select `main` and `/ (root)`.
3. In **Settings → Actions → General**, allow GitHub Actions to read and write repository contents.
4. Run the workflow once from **Actions → Update Ranobes RSS → Run workflow**.
5. After the first successful run and Pages deployment, your feed URL will be:
   `https://YOUR-USERNAME.github.io/YOUR-REPOSITORY/feed.xml`
6. Add that URL to Beaky News. Name: `Ranobes Latest Updates`.

The workflow refreshes every 30 minutes. It deliberately fails if it cannot find novel links, so it will not overwrite the feed with an empty list.

## Important
The page parser is conservative and may need selector updates if Ranobes changes its layout or blocks automated requests. Verify that the first workflow run succeeds before adding the URL in Beaky News. The RSS entries include novel title, link, and a short card description. Cover images are included as enclosures when they are present in the listing markup.
