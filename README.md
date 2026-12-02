# Pixel Serpent

A pixel snake roams a simulated contribution calendar, clears the board, and returns home as your name lights up in gradient pixels.

![A pink snake clears the calendar and reveals Dream in gradient pixels](./assets/demo.gif)

A 10-second accelerated preview of the full animation. The default SVG runs for 47 seconds per round.

**[Use it now](#copy-into-your-readme) · [Choose a theme](#themes) · [Customize your name](#make-it-yours)**

## Copy into your README

Paste this into your GitHub profile README to use the pink **Dream** animation.

```markdown
[![Pixel Serpent](https://raw.githubusercontent.com/irvingdayDreamer/pixel-serpent/main/assets/pixel-serpent.svg)](https://github.com/irvingdayDreamer/pixel-serpent)
```

The board uses generated sample cells. Your GitHub contribution count has no effect on the animation.

## Themes

Each theme includes a complete configuration and a ready-to-use animated SVG. Click a preview to open its animation.

| Theme | Pixel finale | Configuration |
| --- | --- | --- |
| Rose | [![Rose gradient pixel Dream](./assets/pixel-serpent-preview.png)](./assets/pixel-serpent.svg) | [Default](./config.json) |
| Arctic | [![Arctic blue pixel Dream](./assets/arctic-preview.png)](./assets/arctic.svg) | [Arctic](./themes/arctic.json) |
| Mint | [![Mint green pixel Dream](./assets/mint-preview.png)](./assets/mint.svg) | [Mint](./themes/mint.json) |

Copy a theme directly by changing the image filename in the snippet to `arctic.svg` or `mint.svg`.

To personalize a theme after cloning your fork, edit its JSON file and regenerate your profile animation.

```sh
python3 generate.py --config themes/arctic.json --output assets/pixel-serpent.svg
```

Use `themes/mint.json` for Mint, or edit `config.json` for Rose.

## Make it yours

Requires Python 3.9 or newer. The generator uses the Python standard library.

1. Fork this repository using GitHub's **Fork** button.
2. Clone your fork, replacing `YOUR_USERNAME` with your GitHub username.

```sh
git clone https://github.com/YOUR_USERNAME/pixel-serpent.git
cd pixel-serpent
```

3. Edit `config.json` to choose your text, colors and timing.
4. Generate your SVG.

```sh
python3 generate.py
```

5. Open `assets/pixel-serpent.svg` in your browser to preview it, then commit and push.

```sh
git add config.json themes assets/pixel-serpent.svg
git commit -m "Customize Pixel Serpent"
git push
```

6. Paste this into your profile README, replacing `YOUR_USERNAME` with your username.

```markdown
![My Pixel Serpent](https://raw.githubusercontent.com/YOUR_USERNAME/pixel-serpent/main/assets/pixel-serpent.svg)
```

Run the generator again whenever you change the configuration. It produces a self-contained SVG that plays directly inside GitHub READMEs.

## Configuration

All colors use six-digit hex values such as `#ff83ab`.

| Setting | What it changes | Allowed values |
| --- | --- | --- |
| `text` | Pixel word revealed after clearing the board | 1–9 English letters, digits, spaces, hyphens or underscores |
| `background` | Background gradient, from left to right | 2–8 colors |
| `tiles` | Palette for the simulated contribution cells | 2–8 colors |
| `snake` | Snake colors, from head to tail | Exactly 5 colors |
| `text_gradient` | Gradient across the pixel word | 2–8 colors |
| `empty_tile` | Empty cell color | One color |
| `grid_line` | Empty cell outline color | One color |
| `round_seconds` | Duration of one clear-and-reveal round | 12–180 seconds |
| `density` | Share of cells initially filled | 0.1–0.85 |
| `seed` | Generated board and routes | Integer |

The default theme is charcoal to rose, with a red-to-pink pixel **Dream** finale. Most letters use uppercase pixel shapes. The lowercase `r`, `e`, `a` and `m` have dedicated shapes.

You can also choose a configuration file and output path.

```sh
python3 generate.py --config config.json --output assets/pixel-serpent.svg
```

## Animation behavior

- A 53-column, 7-row calendar uses simulated activity.
- Two seeded routes alternate. Each route clears every filled cell before the finale.
- The snake moves between adjacent cells and avoids its body.
- The pixel word fades in during the return trip, then the board resets.
- The default round lasts 47 seconds. The word appears near the end.
- Reduced-motion preferences display a still board with the pixel word.

Routes are computed when you generate the SVG and repeat during playback. The same configuration produces the same output. GitHub caches images, so updated animations can take time to appear. To show a particular version immediately, replace `main` in the image URL with your commit SHA.

## 中文快速使用

直接复制上面的第一段 Markdown 即可使用默认动画。想改名字、黑粉渐变、方块颜色或速度，先 Fork 项目，修改 `config.json`，运行 `python3 generate.py`，然后提交生成的 SVG。最后把引用链接中的用户名改成自己的。名字支持 1–9 个英文字母、数字、空格、连字符或下划线。

## Sharing

[Copy a short project introduction](./docs/SHARING.md) for your post or demo. The full animation and the 10-second preview are included in `assets/`.

## License

MIT. See [LICENSE](./LICENSE).

The contribution-calendar snake concept was inspired by [Platane/snk](https://github.com/Platane/snk). This project contains its own Python generator, pixel lettering and SVG animation.
