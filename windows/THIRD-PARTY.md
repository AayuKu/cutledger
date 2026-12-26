# CutLedger 0.7.2 for Windows • third-party software

CutLedger's MIT license covers its own code. Other components retain their licenses. This document records the Windows packaging review and distribution boundaries. It is not a legal opinion or an assessment of codec patents in every jurisdiction.

## In the installer

- [Resolve MCP](https://github.com/samuelgursky/davinci-resolve-mcp/tree/f06df4336f0d7fca5d2af425509a7342a01e703d), Python source from version 5.14.65, MIT. See resolve/LICENSE.
- [WebView2 SDK 1.0.2903.40](https://www.nuget.org/packages/Microsoft.Web.WebView2/1.0.2903.40), Microsoft BSD-style license. The SDK DLLs are accompanied by WebView2-LICENSE.txt and WebView2-NOTICE.txt. The separate browser runtime and .NET Framework come from Windows or Microsoft.
- [Whisper Tiny](https://huggingface.co/Systran/faster-whisper-tiny/tree/d90ca5fe260221311c53c58e660288d3deb8d356), MIT. The converted weights, tokenizer and configuration include the model card and [OpenAI notice](Whisper-LICENSE.txt).
- [Models.dev](https://models.dev/), MIT notice in app/models-dev-LICENSE.txt. CutLedger uses a shortlist of five model IDs.
- Built with [Inno Setup](https://jrsoftware.org/isinfo.php) 7.1.1. See [Inno Setup license](Inno-Setup-LICENSE.txt). The setup engine retains its attribution.
- 39 Python distributions, with upstream license and metadata files preserved in runtime/Lib/site-packages. For packages with multiple license choices, the installer retains all notices.

## Downloaded directly by the user's PC during setup

Setup checks each archive's SHA-256 before extraction. The installer and public source archive do not contain these third-party binaries. Internet access is required during setup. Downloads reveal ordinary connection information to the respective hosts. No project files or API keys are involved.

- [CPython 3.12.10 Windows embeddable package](https://www.python.org/downloads/release/python-31210/), PSF license and incorporated notices in runtime/LICENSE.txt. Includes its own runtime DLLs. No DLLs are copied from unrelated applications.
- [Gyan FFmpeg 9.1 Essentials](https://github.com/GyanD/codexffmpeg/releases/tag/9.1), GPL v3. The user downloads the publisher's archive directly. CutLedger runs FFmpeg and FFprobe as separate processes. See bin/LICENSE, bin/README.txt and [FFmpeg licensing](https://ffmpeg.org/legal.html).
- [OpenCV face detector](https://github.com/opencv/opencv/blob/4.14.0/data/haarcascades/haarcascade_frontalface_default.xml), Intel permissive license preserved inside the XML file. The XML comes inside the OpenCV wheel.
- 19 packages directly from the Python Package Index, including native libraries, the audio model runtime, MPL components and packages with separate codec libraries. The table identifies distribution-level licenses. They do not replace additional terms of components inside a wheel. In particular PyAV and OpenCV can include FFmpeg components, NumPy bundles numerical libraries and CTranslate2 includes native dependencies. Do not redistribute a copy of the installed folder based on this inventory.
- DaVinci Resolve, the FreeLLMAPI gateway and cloud model access are separate products. No provider credentials or Resolve binaries ship here.

## Additional upstream notices

Three downloads have license declarations in package metadata but no standalone license file in the Windows wheel. See the upstream license texts for [CTranslate2 (MIT)](https://github.com/OpenNMT/CTranslate2/blob/master/LICENSE), [FlatBuffers (Apache 2.0)](https://github.com/google/flatbuffers/blob/master/LICENSE) and [Tokenizers (Apache 2.0)](https://github.com/huggingface/tokenizers/blob/main/LICENSE). The user downloads each directly from PyPI.

## Python inventory

The [lock file](wheels.lock) includes exact upstream URLs and hashes. Package links lead to the corresponding release.

| Package | Version | Declared license | Supplied by |
|---|---|---|---|
| [annotated_doc](https://pypi.org/project/annotated_doc/0.0.7/) | 0.0.7 | MIT | Installer |
| [annotated_types](https://pypi.org/project/annotated_types/0.8.0/) | 0.8.0 | MIT | Installer |
| [anyio](https://pypi.org/project/anyio/4.16.0/) | 4.16.0 | MIT | Installer |
| [attrs](https://pypi.org/project/attrs/26.1.0/) | 26.1.0 | MIT | Installer |
| [av](https://pypi.org/project/av/19.1.0/) | 19.1.0 | BSD-3-Clause | PyPI download |
| [certifi](https://pypi.org/project/certifi/2026.11.20/) | 2026.11.20 | MPL-2.0 | PyPI download |
| [cffi](https://pypi.org/project/cffi/2.1.1/) | 2.1.1 | MIT-0 | PyPI download |
| [click](https://pypi.org/project/click/8.5.1/) | 8.5.1 | BSD-3-Clause | Installer |
| [colorama](https://pypi.org/project/colorama/0.4.6/) | 0.4.6 | BSD License | Installer |
| [cryptography](https://pypi.org/project/cryptography/51.0.1/) | 51.0.1 | Apache-2.0 OR BSD-3-Clause | PyPI download |
| [ctranslate2](https://pypi.org/project/ctranslate2/4.9.2/) | 4.9.2 | MIT | PyPI download |
| [faster_whisper](https://pypi.org/project/faster_whisper/1.2.1/) | 1.2.1 | MIT | PyPI download |
| [filelock](https://pypi.org/project/filelock/4.3.2/) | 4.3.2 | MIT | Installer |
| [flatbuffers](https://pypi.org/project/flatbuffers/25.12.19/) | 25.12.19 | Apache 2.0 | PyPI download |
| [fsspec](https://pypi.org/project/fsspec/2026.9.0/) | 2026.9.0 | BSD-3-Clause | Installer |
| [h11](https://pypi.org/project/h11/0.16.0/) | 0.16.0 | MIT | Installer |
| [hf_xet](https://pypi.org/project/hf_xet/1.8.0/) | 1.8.0 | Apache-2.0 | PyPI download |
| [httpcore](https://pypi.org/project/httpcore/1.0.9/) | 1.0.9 | BSD-3-Clause | Installer |
| [httpcore2](https://pypi.org/project/httpcore2/2.18.0/) | 2.18.0 | BSD-3-Clause | Installer |
| [httpx](https://pypi.org/project/httpx/0.29.0/) | 0.29.0 | BSD-3-Clause | Installer |
| [httpx2](https://pypi.org/project/httpx2/2.18.0/) | 2.18.0 | BSD-3-Clause | Installer |
| [httpx_sse](https://pypi.org/project/httpx_sse/0.4.3/) | 0.4.3 | MIT | Installer |
| [huggingface_hub](https://pypi.org/project/huggingface_hub/2.6.0/) | 2.6.0 | Apache-2.0 | PyPI download |
| [idna](https://pypi.org/project/idna/3.22/) | 3.22 | BSD-3-Clause | Installer |
| [jsonschema](https://pypi.org/project/jsonschema/4.26.0/) | 4.26.0 | MIT | Installer |
| [jsonschema_specifications](https://pypi.org/project/jsonschema_specifications/2025.9.1/) | 2025.9.1 | MIT | Installer |
| [markdown_it_py](https://pypi.org/project/markdown_it_py/4.3.0/) | 4.3.0 | MIT License | Installer |
| [mcp](https://pypi.org/project/mcp/1.30.0/) | 1.30.0 | MIT | Installer |
| [mdurl](https://pypi.org/project/mdurl/0.1.2/) | 0.1.2 | MIT License | Installer |
| [numpy](https://pypi.org/project/numpy/2.5.5/) | 2.5.5 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | PyPI download |
| [onnxruntime](https://pypi.org/project/onnxruntime/1.32.0/) | 1.32.0 | MIT License | PyPI download |
| [opencv_python](https://pypi.org/project/opencv_python/4.14.0.94/) | 4.14.0.94 | Apache 2.0 | PyPI download |
| [packaging](https://pypi.org/project/packaging/26.4/) | 26.4 | Apache-2.0 OR BSD-2-Clause | Installer |
| [protobuf](https://pypi.org/project/protobuf/7.36.2/) | 7.36.2 | 3-Clause BSD License | PyPI download |
| [pyaaf2](https://pypi.org/project/pyaaf2/1.7.1/) | 1.7.1 | MIT | Installer |
| [pycparser](https://pypi.org/project/pycparser/3.12/) | 3.12 | BSD-3-Clause | Installer |
| [pydantic](https://pypi.org/project/pydantic/2.14.4/) | 2.14.4 | MIT | Installer |
| [pydantic_core](https://pypi.org/project/pydantic_core/2.50.5/) | 2.50.5 | MIT | PyPI download |
| [pydantic_settings](https://pypi.org/project/pydantic_settings/2.16.4/) | 2.16.4 | MIT | Installer |
| [pygments](https://pypi.org/project/pygments/2.21.0/) | 2.21.0 | BSD-2-Clause | Installer |
| [pyjwt](https://pypi.org/project/pyjwt/2.15.1/) | 2.15.1 | MIT | Installer |
| [python_dotenv](https://pypi.org/project/python_dotenv/1.2.4/) | 1.2.4 | BSD-3-Clause | Installer |
| [python_multipart](https://pypi.org/project/python_multipart/0.0.34/) | 0.0.34 | Apache-2.0 | Installer |
| [pywin32](https://pypi.org/project/pywin32/312/) | 312 | PSF | PyPI download |
| [pyyaml](https://pypi.org/project/pyyaml/6.0.4/) | 6.0.4 | MIT | PyPI download |
| [referencing](https://pypi.org/project/referencing/0.37.0/) | 0.37.0 | MIT | Installer |
| [rich](https://pypi.org/project/rich/15.0.0/) | 15.0.0 | MIT | Installer |
| [rpds_py](https://pypi.org/project/rpds_py/2026.9.1/) | 2026.9.1 | MIT | PyPI download |
| [shellingham](https://pypi.org/project/shellingham/1.5.4/) | 1.5.4 | ISC License | Installer |
| [sse_starlette](https://pypi.org/project/sse_starlette/3.8.0/) | 3.8.0 | BSD-3-Clause | Installer |
| [starlette](https://pypi.org/project/starlette/1.10.0/) | 1.10.0 | BSD-3-Clause | Installer |
| [tokenizers](https://pypi.org/project/tokenizers/0.23.3/) | 0.23.3 | Apache Software License | PyPI download |
| [tqdm](https://pypi.org/project/tqdm/4.70.1/) | 4.70.1 | MPL-2.0 AND MIT | PyPI download |
| [truststore](https://pypi.org/project/truststore/0.10.5/) | 0.10.5 | MIT | Installer |
| [typer](https://pypi.org/project/typer/0.29.3/) | 0.29.3 | MIT | Installer |
| [typing_extensions](https://pypi.org/project/typing_extensions/4.16.0/) | 4.16.0 | PSF-2.0 | Installer |
| [typing_inspection](https://pypi.org/project/typing_inspection/0.4.5/) | 0.4.5 | MIT | Installer |
| [uvicorn](https://pypi.org/project/uvicorn/0.56.0/) | 0.56.0 | BSD-3-Clause | Installer |
