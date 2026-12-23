# Obsidian for FreshRSS

A minimal, near-black theme for FreshRSS with a flat interface, muted sage
accents, custom SVG icons and a focused reading layout.

![Theme design preview](obsidian/thumbs/original.png)

*Design preview, not a screenshot of a running installation.*

## Features

- Flat, dark surfaces and subtle borders.
- Consistent toolbar and article action buttons.
- Custom SVG icons with distinct read, unread and favorite states.
- Centered desktop article feed respecting the FreshRSS content-width setting.
- CSS Grid layout for the desktop Normal view; native layouts for other views.
- No extensions, JavaScript, external fonts or build-time dependencies.

## Installation

Download `freshrss-obsidian-vX.Y.Z.zip` from the repository's **Releases**
section. Extract it so the `obsidian` directory is inside
`<FreshRSS>/p/themes/`:

```text
p/themes/
└── obsidian/
    ├── metadata.json
    ├── obsidian.css
    ├── icons/
    └── thumbs/
```

Open your FreshRSS instance, go to the display settings, select **Obsidian**
and save. Disable emoji icons to use the theme's SVG icons.

### Docker Compose

Extract the archive into a `themes/` directory next to your existing
Compose file. Add the following bind mount to your existing FreshRSS service
without replacing its other volumes:

```yaml
services:
  freshrss:
    volumes:
      - ./themes/obsidian:/var/www/FreshRSS/p/themes/obsidian:ro
```

Apply the configuration (adjust the service name if necessary):

```sh
docker compose config -q
docker compose up -d --no-deps --pull never freshrss
```

The example targets the standard FreshRSS Docker image. Adjust the container
path for other images.

### Updating and removing

Replace the existing `obsidian/` directory contents with the new release,
including icons. Reload the page, using a hard refresh if necessary.
With a directory bind mount, a container restart is normally unnecessary.

To remove the theme, first select another theme in FreshRSS, then remove the
theme directory or its mount. Feed subscriptions, filters and stored articles
are unaffected.

## Recommended settings

- Normal view, with feed name, favicon, date, summary and article actions enabled.
- Medium or thin content width.
- Thumbnails according to preference.
- Open articles within FreshRSS for expandable reading.

The theme follows the native FreshRSS markup and display preferences. It does
not add information that is absent from that markup, such as tags on collapsed
articles when they are only rendered in the expanded content.

## Compatibility

Developed against the FreshRSS 1.31.0-era markup and its built-in Dark and
Origine styles. These styles are loaded from the installed FreshRSS instance,
not bundled into this project. Compatibility with other versions is not
guaranteed.

The width setting applies to the desktop Normal view (above 840px), including
collapsed and read articles. Thin, medium and large widths are 720, 850 and
1100px respectively; narrower screens retain the native responsive layout.
A modern browser supporting CSS Grid and `:has()` is required.

## Development

Python 3.10+ and its standard library are enough to validate and package the
theme:

```sh
python -m unittest discover -s tests
python scripts/build.py
```

The installable ZIP and its SHA-256 checksum are written to `dist/`. The
archive contains the `obsidian/` directory, ready to extract into
`p/themes/`.

An optional browser fixture checks the layout against a local FreshRSS source
checkout:

```sh
python -m pip install playwright
python -m playwright install chromium
python tests/check.py /path/to/FreshRSS
```

Set `CHROMIUM_PATH` if using a system Chromium executable. The fixture
exercises layout, toolbar actions, article expansion and responsive widths;
it is not a full integration test. Live installation and browser compatibility
should be checked separately.

## Releases

GitHub Actions validates and packages the theme for branch pushes, pull
requests and manual runs. Build artifacts are available on the workflow run.

To publish a release, update the version in `obsidian/metadata.json` and
the changelog, commit the changes, and push a matching version tag.
For example (using the current version):

```sh
git tag -a v1.2.0 -m "Release v1.2.0"
git push origin v1.2.0
```

The workflow checks that the tag matches the metadata version, creates a
GitHub Release with generated release notes, and attaches the installable ZIP
and SHA-256 checksum. No personal access token or external service is needed.

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

## Resources

- [FreshRSS theme installation](https://freshrss.github.io/FreshRSS/en/admins/11_Themes.html)
- [FreshRSS frontend design](https://freshrss.github.io/FreshRSS/en/developers/04_Frontend/02_Design.html)
