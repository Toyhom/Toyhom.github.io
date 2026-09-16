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

- 论文：编辑 `_data/publications.yml`。每条记录包含 `title`、`authors`、`venue`、
  `category`（`representative` / `other` / `preprint`）、`abstract` 和 `links`。
  保留摘要来源与核验日期。研究词云会在页面加载时自动读取**全部条目**的标题和摘要，
  无需另画图片、填写关键词或重新生成静态图。页面访问时不会请求外部论文网站。
- 科研贡献：编辑 `_data/research_contributions.yml`。每个条目有稳定的 `id` 和
  `en` / `zh` 文案；可选 `url`；审稿机构使用共用的 `venues` 数组。两个页面通过
  `_includes/research-contributions.html` 循环呈现，新增条目无需修改页面。
- 词云的说明、覆盖率和词频表已中英文化；词汇保留论文原文英文，避免翻译改变词频。

更新摘要与检查数据：

```sh
python -m pip install -r scripts/requirements.txt
python scripts/refresh_publications.py          # 仅核验，不修改文件
python scripts/refresh_publications.py --write  # 将成功核验的原始摘要写回
python scripts/test_publications.py
node scripts/test_wordcloud.js
```

摘要采集支持 ACL Anthology、arXiv、NeurIPS 和 Crossref。采集前检查标题与作者；
失败时保留原数据、输出 REVIEW/MISSING SOURCE 并返回非零退出码，不生成虚构摘要。
它只更新本地已有条目，不会自动把同名作者的论文加入列表。新增论文仍先添加一条
本地记录，再运行采集脚本。首次核验与来源说明见 `scripts/PUBLICATION_AUDIT.md`。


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
