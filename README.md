# 文明的尽头 · Last Light

几百万年前，这里的居民用一座环星港包住了恒星。如今只剩半座港口，货列停在断轨旁。一艘来自地球的探测器刚刚抵达。

![一颗橙红色恒星从破碎的戴森球中露出，蓝白星云横贯画面，右下角是远帆号探测器](work/preview.jpg)

**65,536 × 32,768**　·　21.47 亿像素　·　Blender 5.3.1　·　Cycles

**[在线放大看](https://zhangchuancheng.github.io/end-of-civilization/)**　·　[查看作品文件与下载说明](https://github.com/zhangchuancheng/end-of-civilization/releases)　·　[浏览建模与渲染源码](src/)

## 画面中的细节

| 环星港 | 远帆 YF-07 |
|:--|:--|
| ![环星港的机械结构](work/port65.jpg) | ![探测器外壳上的隔热金箔、线路与编号](work/probe-detail65.jpg) |
| **断轨旁的货列** | **星际尘埃** |
| ![停在轨道上的运输列车](work/train65.jpg) | ![深空中的冷色星云](work/cloud65.jpg) |

## 浏览全图

离线查看器按需读取 8 层共 10,923 张 JPEG 图块。解压后，将 `放大看.html` 和 `tiles` 文件夹放在一起，用浏览器打开 HTML 文件。也可以直接使用底部的视角按钮。

| 快捷键 | 操作 |
|---|---|
| 1 / 2 / 3 | 环星港、日珥、断轨 |
| 4 / 5 / 6 | 探测器、星云、货列 |
| R / 0 | 原始像素、全景 |
| F / H | 切换全屏、隐藏或显示控制栏 |

滚轮或双指缩放，拖动画面移动，双击放大。

## 场景与渲染

场景包括 9 组物体、34 种材质和约 805 万个三角面。恒星与机械外壳在同一台相机下分 128 个区域渲染，邻接处各预留 80 像素。所有分区共享同一份光晕数据，以保持跨区的光照过渡。星云由程序生成，按主相机的视角构图。

16 位 RGB 母版在裁去重叠边后无损拼接，已逐像素核对。


## 下载与还原

在 [v1.0.0 发布页](https://github.com/zhangchuancheng/end-of-civilization/releases/tag/v1.0.0) 选择需要的文件。GitHub 自动生成的 Source code 压缩包只含源码和预览。

| 文件 | 内容 |
|---|---|
| [Last-Light-Viewer.zip](https://github.com/zhangchuancheng/end-of-civilization/releases/download/v1.0.0/Last-Light-Viewer.zip) | 985 MB，含查看器和全套图块，解压即可离线浏览 |
| [Last-Light.blend](https://github.com/zhangchuancheng/end-of-civilization/releases/download/v1.0.0/Last-Light.blend) | 238 MB，可编辑工程，两张纹理均已打包 |
| `Last-Light-65536x32768.tif.001` 至 `.014` | 14 个分卷，合并后得到 7,391,582,780 字节的 16 位 BigTIFF |
| [SHA256SUMS.txt](https://github.com/zhangchuancheng/end-of-civilization/releases/download/v1.0.0/SHA256SUMS.txt) | 工程、查看器压缩包与每个分卷的 SHA-256 |

把 14 个分卷放在同一个文件夹，保留原文件名，另留 7.4 GB 以上空闲空间。请用支持 BigTIFF 的软件打开合并后的图像。只想欣赏画面时，使用查看器更方便。

<details>
<summary>Windows 下用 PowerShell 合并并校验</summary>

在分卷所在目录执行下面的命令。脚本只新建文件，已有同名母版时会停止。

```powershell
& {
    $name = 'Last-Light-65536x32768.tif'
    $parts = 1..14 | ForEach-Object { Get-Item -LiteralPath ("{0}.{1:000}" -f $name, $_) -ErrorAction Stop }
    if ($parts.Count -ne 14) { throw 'Missing parts' }
    $out = [IO.File]::Open((Join-Path $PWD.Path $name), 'CreateNew', 'Write')
    try {
        foreach ($part in $parts) {
            $stream = $part.OpenRead()
            try { $stream.CopyTo($out) } finally { $stream.Dispose() }
        }
    } finally { $out.Dispose() }
    if ((Get-FileHash -LiteralPath $name -Algorithm SHA256).Hash -ne '1dc929e8a76f4aacd16e6e71a4f9c80c1a73a4bf13067b488e3160d1c48e6549') {
        throw 'Checksum mismatch'
    }
    'OK'
}
```

</details>

<details>
<summary>macOS 或 Linux 下合并并校验</summary>

在分卷所在目录运行。合并后比对[母版校验值](work/MASTER.sha256)。

```sh
(set -C && cat Last-Light-65536x32768.tif.0?? > Last-Light-65536x32768.tif) &&
shasum -a 256 Last-Light-65536x32768.tif
```

</details>

## 从源码重建

工程默认按原始宽高的 6% 预览。使用 Blender 5.3.1 验证过，分区脚本采用 NVIDIA OptiX。请在新解压的源码目录中操作，保留原有的 `work` 目录。以下命令假设能在终端中直接运行 `blender` 和 `python`。

<details>
<summary>生成材质、重建几何并检查工程</summary>

```sh
python -m pip install numpy pillow
python src/armor.py
python src/sky.py
blender -b --factory-startup --python-exit-code 1 -P src/main.py -- --build --save --size 65536 --samples 96
blender -b --factory-startup "文明的尽头.blend" --python-exit-code 1 -P src/render.py
```

</details>

<details>
<summary>从下载的 Blender 文件渲染原始尺寸</summary>

把下载的 `Last-Light.blend` 放在源码根目录。若使用自行重建的工程，把下方文件名换成 `文明的尽头.blend`。请预留充足空间，原始分区、裁切分区和母版在拼接期间会同时存在。脚本会跳过已经生成的分区和母版，切换场景时请使用新目录。

```sh
python -m pip install numpy pyvips pyvips-binary
blender -b "Last-Light.blend" --python-exit-code 1 -P src/atlas.py -- --halo
blender -b "Last-Light.blend" --python-exit-code 1 -P src/atlas.py -- --samples 80
python -X utf8 src/check_sectors.py
python src/print_room.py
python src/print_room.py --final
```

</details>
