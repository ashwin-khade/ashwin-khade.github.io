# Ashwin Khade's website

## See the site
Double-click **Preview Site.command**. It rebuilds the site and opens it in your browser.

## Write a blog post
1. In `posts`, copy `_template.md` and give it a short name, such as `lessons-from-my-first-agent.md`. The name becomes the web address.
2. Change the title, date and summary at the top, then write below the second `---`.
3. Double-click **Preview Site.command**.

**Not ready yet?** Keep the post in the `drafts` folder. It shows in your preview, marked as a draft, but it is never uploaded. When it is ready, update the date and move it to `posts`. Files that start with `_` are always ignored.

## Change other things
- **Headshot:** put it in `photo`, named `headshot.jpg` (`.png` and `.webp` also work). It is shown in a circle, so a square photo with your face in the middle works best.
- **Projects:** each one is a file in `projects`, shown in file-name order. `featured: yes` also puts it on the home page.
- **Page text:** `pages`. If you need a dollar sign there, type it twice: `$$`.
- **Job title, email and LinkedIn:** `site.toml`.
- **Link preview image** (shown on LinkedIn): `static/share.png`, 1200 x 630 pixels. It is a picture, so it doesn't update when you change your photo or job title.
- **Colours and fonts:** `static/style.css`.

## Update the live site
The site is at https://ashwin-khade.github.io. It rebuilds itself whenever a file changes on GitHub.

**To add a post in your browser:** open https://github.com/ashwin-khade/ashwin-khade.github.io/upload/main/posts, drag in the `.md` file, and choose **Commit changes**. Check the **Actions** tab for a green tick.

**To change something else:** open the file on GitHub, click the pencil, edit, and commit. Make the same change in this folder so the two copies match.

Everything uploaded there is public. The `drafts` folder stays on this computer.
