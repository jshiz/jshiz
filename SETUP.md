# Install your GitHub profile

This is a complete profile design, prepared for **https://github.com/jshiz**. It has not been published and your live bio, pins, and avatar have not been changed.

## 1. Add the profile files

GitHub displays a public repository's root README on your profile when the repository has the same name as your username.

Create the public repository **jshiz/jshiz** if it does not already exist: [Create repository](https://github.com/new?name=jshiz&description=The%20creative%20lab%20of%20jShiz%20at%20Waldo7Labs).

For the visual profile alone, upload **README.md** and the complete **assets** folder to the repository root. Do not upload the ZIP itself or put the files inside an extra `jshiz-profile-kit` folder. Commit the files and open your profile.

The animated GIFs start working immediately. The contribution graphic already contains a real snapshot, dated inside the image.

## 2. Enable contribution refreshes

Also add **scripts/refresh_contributions.py**, **data/contributions.json**, and **.github/workflows/profile.yml** with those exact paths. The easiest way to keep the workflow folder is to upload the extracted kit with Git or create the workflow file using GitHub's file editor.

The native GitHub Actions workflow refreshes the contribution images every day and can also run manually under **Actions → Refresh profile activity → Run workflow**. It uses the public contribution page, Python's standard library, and the repository's built-in Actions token for the output commit. No personal token or third-party statistics server is needed.

Only the two activity images and their public calendar data are updated. A failed download leaves the last successful images intact. Branch rules or repository Actions policy can prevent the output commit; the existing graphics remain usable. GitHub can pause scheduled workflows in inactive public repositories after 60 days.

## 3. Update the sidebar

Open [Public profile settings](https://github.com/settings/profile). Copy the name, bio, website, and optional status from **PROFILE.md**. Use **Customize your pins** on the profile to select your showcase repositories. Upload your new portrait after it is created.

## How the design works

- The header includes orbiting light trails and a looping typing effect.
- The mobile header has its own layout so the desktop banner is not squeezed.
- Visitors requesting reduced motion get a static header; the SVG contribution scan also honors reduced motion.
- Project cards and links point to your public work. No stars, live visitor numbers, skill ratings, or synthetic contribution totals are invented.
- The animation belongs to the profile README. GitHub's surrounding interface, standard contribution chart, and activity feed keep their native layout.
- `assets/header.svg` and `assets/header-mobile.svg` are editable vector sources. The README uses GIF exports for the hero and self-contained SVGs for the other artwork.
- The GIF loop is 12 seconds. The terminal changes among three short building phrases. Everything essential is also readable in the README text.

## Rebuild or adjust

Run `python3 scripts/build_art.py` to regenerate the vector artwork and GIF frame sources. `node scripts/render_art.cjs` renders the frames and still images with the `sharp` package, and `python3 scripts/export_gifs.py` uses FFmpeg to create the final GIFs. The initial exports are included, so none of these tools is needed just to upload the profile.

Run `python3 scripts/refresh_contributions.py --username jshiz` to refresh the contribution SVGs locally. The script reads only the publicly visible calendar and validates it before writing output. It is not a real-time widget and cannot reveal private repository details.

## References

- [GitHub profile README requirements](https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme)
- [GitHub personal profile settings and bio limit](https://docs.github.com/en/account-and-profile/tutorials/personalize-your-profile)
- [GitHub README images and GIFs](https://docs.github.com/en/account-and-profile/concepts/personal-profile)
- [GitHub Markdown sanitization](https://github.com/github/markup)
- [GitHub scheduled workflow behavior](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)
- [Waldo7Labs public website and portfolio](https://waldo7labs.com/)

Prepared September 10, 2026. The connected account identity was verified as jshiz, but repository access and profile-settings writes were not available through the connected tools. Installation is the remaining account step.
