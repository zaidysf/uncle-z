# Uncle Z

The company site is plain HTML and CSS. Publish the files as they are. There is no package install, build step or server-side template.

## Pages

English lives in `index.html` at `/`. Indonesian lives in `id/index.html` at `/id/`. Both pages link to each other. Keep their app shelves, product descriptions, platform notes, store links and JSON-LD lists in sync with `llms.txt`. The two home share pictures are in `assets/og-home-*.png`.

The host serves extensionless addresses for `privacy.html`, `refund.html`, `terms.html`, `toolzpad.html`, `play.html` and `arcade.html`. Keep the files and the existing redirects. The sitemap lists canonical pages only. The résumé is available at `/Zaid-Yasyaf-Resume.pdf`.

Company, policy and ToolzPad pages share `style.css`. The game pages keep their interactive layouts and share font declarations in `games.css`. Fonts and their licenses are in `fonts/`. The product screens show examples. The ZaditOS checkout is the mobile POS example from the 31 December 2026 product review.

## Checks

Run the offline checks with Python 3.9 or later from the repository root.

```sh
python3 -B -m unittest discover -s tests -v
```

The policy tests compare the words of each document with the original English text. Only change the expected values for an approved policy revision. Check store destinations separately with normal GET requests before publishing.

## Contact

[hello@uncle-z.com](mailto:hello@uncle-z.com)
