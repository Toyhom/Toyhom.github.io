A Github Pages template for academic websites. This was forked (then detached) by [Stuart Geiger](https://github.com/staeiou) from the [Minimal Mistakes Jekyll Theme](https://mmistakes.github.io/minimal-mistakes/), which is © 2016 Michael Rose and released under the MIT License. See LICENSE.md.

I think I've got things running smoothly and fixed some major bugs, but feel free to file issues or make pull requests if you want to improve the generic template / theme.

### Note: if you are using this repo and now get a notification about a security vulnerability, delete the Gemfile.lock file. 

# Instructions

1. Register a GitHub account if you don't have one and confirm your e-mail (required!)
1. Fork [this repository](https://github.com/academicpages/academicpages.github.io) by clicking the "fork" button in the top right. 
1. Go to the repository's settings (rightmost item in the tabs that start with "Code", should be below "Unwatch"). Rename the repository "[your GitHub username].github.io", which will also be your website's URL.
1. Set site-wide configuration and create content & metadata (see below -- also see [this set of diffs](http://archive.is/3TPas) showing what files were changed to set up [an example site](https://getorg-testacct.github.io) for a user with the username "getorg-testacct")
1. Upload any files (like PDFs, .zip files, etc.) to the files/ directory. They will appear at https://[your GitHub username].github.io/files/example.pdf.  
1. Check status by going to the repository settings, in the "GitHub pages" section
1. (Optional) Use the Jupyter notebooks or python scripts in the `markdown_generator` folder to generate markdown files for publications and talks from a TSV file.

See more info at https://academicpages.github.io/

## To run locally (not on GitHub Pages, to serve on your own computer)

1. Clone the repository and made updates as detailed above
1. Make sure you have ruby-dev, bundler, and nodejs installed: `sudo apt install ruby-dev ruby-bundler nodejs`
1. Run `bundle clean` to clean up the directory (no need to run `--force`)
1. Run `bundle install` to install ruby dependencies. If you get errors, delete Gemfile.lock and try again.
1. Run `bundle exec jekyll liveserve` to generate the HTML and serve it from `localhost:4000` the local server will automatically rebuild and refresh the pages on change.

# Changelog -- bugfixes and enhancements

There is one logistical issue with a ready-to-fork template theme like academic pages that makes it a little tricky to get bug fixes and updates to the core theme. If you fork this repository, customize it, then pull again, you'll probably get merge conflicts. If you want to save your various .yml configuration files and markdown files, you can delete the repository and fork it again. Or you can manually patch. 

To support this, all changes to the underlying code appear as a closed issue with the tag 'code change' -- get the list [here](https://github.com/academicpages/academicpages.github.io/issues?q=is%3Aclosed%20is%3Aissue%20label%3A%22code%20change%22%20). Each issue thread includes a comment linking to the single commit or a diff across multiple commits, so those with forked repositories can easily identify what they need to patch.


## 主页内容维护（中英文共用）

- 仅将精选论文（`category: representative`）写入 `_data/publications.yml`。
- 词云使用仓库外的完整论文数据，按标题合并精选论文更新。用 `git config --local wordcloud.source "/path/to/publications.yml"` 指定本机文件。未配置时不会用精选列表覆盖词云。
- 研究区块的原始文案保存在 `_data/research_map.yml`，页面只保留左上角标题。
  词云使用正常紧凑布局，不显示中央卡片、来源说明、底部图例、统计或词频表。
  图片为压缩后的索引色 PNG，不依赖访问者的 JavaScript。
- 科研贡献从 `_data/research_contributions.yml` 读取。`en` / `zh` 各自保留
  原有文案，`separator` 控制原来的标点；通过共享 include 循环呈现。

```sh
python -m pip install -r scripts/requirements.txt
python scripts/refresh_publications.py          # 仅核验，不修改文件
python scripts/refresh_publications.py --write  # 更新摘要并重新生成词云
python scripts/build_wordcloud.py              # 手动修改论文后重新生成图片
python scripts/test_publications.py
python scripts/test_wordcloud.py
node scripts/test_wordcloud.js
```

词云生成器需要 Python、Pillow 和 Node.js；本地自动使用 Arial Bold，Linux 使用
DejaVu Sans Bold，也可用 `WORDCLOUD_FONT` 指定字体文件。生成后一起提交
`images/research-wordcloud.png`、`images/research-wordcloud-mobile.png` 和
`_data/research_wordcloud.yml`。该数据文件仅用于图片缓存版本和离线核验，不显示在网页上。
标题和摘要各计一次，过滤常见英文停用词及论文中的泛化表述，合并常见复数；
不使用手工关键词加权。`scripts/build_wordcloud.py` 的 `MIN_FREQUENCY = 8` 控制
最低词频，`MAX_WORDS = 28` 控制数量上限。字号使用归一化词频的
1.25 次幂映射，最大/最小约 5.5 倍。颜色由固定调色盘随机分配，固定随机种子保证
重复生成不会变色，与主题类别无关。图片内容哈希用于缓存版本，改样式也会刷新缓存。

摘要采集支持 ACL Anthology、arXiv、NeurIPS 和 Crossref，核对标题与作者。
失败时保留原数据并返回非零退出码，不生成虚构摘要。脚本只更新本地已有条目，
不会把同名作者的论文自动加入列表。

### 个人网站图标

图标是深青色对话气泡中的白色 **Y** 与薄荷绿 **T**（Yihong Tang）。
源文件为 `images/favicon.svg`，由矢量路径构成，不依赖字体。
两种语言共用 `_includes/head/custom.html` 的图标引用。

```sh
python -m pip install cairosvg Pillow
python scripts/build_favicons.py
python scripts/test_favicons.py
```

脚本生成浏览器 PNG、多尺寸根目录 `favicon.ico`、Apple Touch Icon 和手机图标。
修改设计后重新生成，并更新 head、manifest 与 browserconfig 中的版本参数，
避免旧图标缓存。Safari 固定标签的单色字母图标单独保存在
`images/safari-pinned-tab.svg`。
