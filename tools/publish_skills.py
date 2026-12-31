"""Export explicitly selected local Skills and optionally publish via Git."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile


SKILLS = (
    "blender-modular-props",
    "character-video-animation",
    "multi-agent-development",
    "unity-ai-asset-pipeline",
    "unity-cli-bridge",
)
TEXT_TYPES = {".md", ".py", ".mjs", ".cs", ".json", ".yaml", ".yml"}
CONTENT_DIRS = {"agents", "assets", "references", "scripts"}
SHOWCASE = {
    "README.md",
    "docs/showcase/carry-box-frame-087.jpg",
    "docs/showcase/pickup-box-unity.jpg",
    "docs/showcase/pickup-box-unity.mp4",
    "docs/showcase/validation.svg",
    "docs/showcase/README.md",
    "tools/publish_skills.py",
    "Publish-Skills.ps1",
    "config/user-paths.template.yaml",
}
LOCAL_PATH = re.compile(
    r"(?i)(?<![\w/])[a-z]:(?:/|\\+)(?!/)|\\\\[\w.-]+\\[\w.$-]+"
    r"|(?<![\w/])/(?:Users|home|mnt|Volumes|private|opt|tmp|var|etc)/"
)
CREDENTIAL = re.compile(
    r"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}"
    r"|-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----"
)


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), *args], check=True, text=True,
        encoding="utf-8", stdout=subprocess.PIPE,
    ).stdout


def ensure_plain(target, repo):
    for part in (target, *target.parents):
        if part == repo:
            return
        if part.is_symlink() or getattr(part, "is_junction", lambda: False)():
            raise SystemExit(f"Linked path blocked: {part.relative_to(repo)}")
    raise SystemExit("Output is outside the repository.")


def sanitize(relative, contents, source):
    if relative.suffix == ".md":
        replacements = (
            (re.escape(source.as_posix() + "/character-video-animation"), "<SKILL_DIR>"),
            (r"(?i)[a-z]:/[^\n'\x60\"]*?/FPS-demo(?=[/\s。，'\x60\"])", "<PROJECT_ROOT>"),
            (r"(?i)[a-z]:/[^\s'\x60\"]*/python(?:\.exe)?", "<PYTHON_EXE>"),
            (r"(?i)[a-z]:/[^\s'\x60\"]*/blender\.exe", "<BLENDER_EXE>"),
        )
        for pattern, replacement in replacements:
            contents = re.sub(pattern, replacement, contents)
        contents = contents.replace(
            "所有任务留在本机。FPS-demo 的外层根为 `<PROJECT_ROOT>`，内层同名目录为 Unity 项目。验证资料放外层 AI-work-pipeline。新任务创建独立配置目录，以下为可复用的实际样例。不要直接修改验证样例或缓存。",
            "请用户提供工作根目录、Unity 项目路径和工具路径。新任务创建独立配置目录。示例中的尖括号占位符由用户填写。",
        ).replace(
            "<PROJECT_ROOT>/AI-work-pipeline/MotionUpgrade_v01/verify", "<JOB_DIR>"
        ).replace(
            "<PROJECT_ROOT>/Assets/scene/dragon-model/DragonDown_v01/DragonDown.blend", "<SOURCE_BLEND>"
        ).replace(
            "选填 armature、mapping、controls、ik、blender、unityProject、unityExe。",
            "选填 armature、mapping、controls、ik。调用 Blender 时填写 blender，使用 Unity 验证时还需填写 unityExe 和 unityProject。",
        )
        contents = contents.replace(
            "此用户的 FPS 测试资产放 <PROJECT_ROOT>，FPS 是其他素材库。", ""
        ).replace(
            "对于其他用户使用当前skill时，务必询问用户当前的工作路径，以及期望的存放路径是什么。",
            "开始前请用户提供工程根目录、输入资产路径和期望的交付目录。",
        )
        if relative.parts[0] == "character-video-animation" and relative.name == "SKILL.md":
            contents = contents.replace(
                "FPS-demo 外层根 <PROJECT_ROOT>。",
                "开始前请用户提供工作根目录、输出目录、输入视频或模型及 Python 和 Blender 路径。需要 Unity 验证时另行确认 Unity 项目与编辑器路径。",
            )
    if relative.as_posix() == "character-video-animation/scripts/motion.py":
        contents = re.sub(
            r"(?m)^( +(?:bl|editor|unity)=path\()cfg\.get\('(blender|unityExe|unityProject)',.+\)\)$",
            r"\1cfg['\2'])",
            contents,
        )
    if relative.as_posix() == "character-video-animation/scripts/diagnostics.py":
        contents = contents.replace(
            "args=p.parse_args()",
            "p.add_argument('--font', type=Path, required=True, help='Font with Chinese glyphs')\nargs=p.parse_args()",
        )
        contents = re.sub(
            r"ImageFont\.truetype\('[a-zA-Z]:/[^'\n]+',s\)",
            "ImageFont.truetype(str(args.font),s)",
            contents,
        )
    if relative.as_posix() == "character-video-animation/references/production.md":
        contents = contents.replace('/scripts/diagnostics.py" "$newOutput/pose.json"', '/scripts/diagnostics.py" "$newOutput/pose.json" --font "<FONT_FILE>"')
    if LOCAL_PATH.search(contents) or CREDENTIAL.search(contents):
        raise SystemExit(f"Publication blocked by an unhandled path or credential in {relative.as_posix()}")
    return "\n".join(line.rstrip() for line in contents.splitlines()).rstrip("\n") + "\n"


def build(source):
    files = {}
    for name in SKILLS:
        root = source / name
        if not (root / "SKILL.md").is_file():
            raise SystemExit(f"Missing {name}/SKILL.md")
        candidates = [root / "SKILL.md"]
        for directory in sorted(CONTENT_DIRS):
            candidates.extend((root / directory).rglob("*"))
        for path in sorted(candidates):
            relative = path.relative_to(source)
            ensure_plain(path, source)
            if not path.is_file() or path.suffix not in TEXT_TYPES or any(p.startswith(".") for p in relative.parts):
                continue
            contents = sanitize(relative, path.read_text(encoding="utf-8-sig"), source)
            if path.suffix == ".py":
                compile(contents, relative.as_posix(), "exec")
            files[relative] = contents.encode("utf-8")
    return files


def replace_file(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temporary = Path(tmp.name)
        try:
            tmp.write(data)
            tmp.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def audit_repository(repo, files, selection):
    """Check the text that would remain in the checkout after the export."""
    tracked = git(repo, "ls-files", "-z").split("\0")
    findings = []
    for name in sorted(set(tracked).union(selection) - {""}):
        relative = Path(name)
        target = repo / relative
        ensure_plain(target, repo)
        data = files.get(relative)
        if data is None:
            if not target.is_file():
                continue
            data = target.read_bytes()
        if data.startswith((b"\xff\xfe", b"\xfe\xff")):
            contents = data.decode("utf-16")
        elif b"\0" in data:
            continue
        else:
            try:
                contents = data.decode("utf-8-sig")
            except UnicodeDecodeError:
                if relative.suffix in TEXT_TYPES or relative.suffix in {".ps1", ".txt", ".svg"}:
                    findings.append(f"{name} (unsupported text encoding)")
                continue
        for number, line in enumerate(contents.splitlines(), 1):
            if LOCAL_PATH.search(line) or CREDENTIAL.search(line):
                findings.append(f"{name}:{number}")
    if findings:
        raise SystemExit("Publication blocked by local paths or credentials:\n" + "\n".join(findings))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path(os.getenv("CODEX_HOME") or Path.home() / ".codex") / "skills")
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--apply", action="store_true", help="Write sanitized files to the checkout")
    parser.add_argument("--push", action="store_true", help="Write, commit and push the selected export files")
    parser.add_argument("--include-showcase", action="store_true", help="Include reviewed README, images and publisher in this commit")
    args = parser.parse_args()
    repo = args.repo.resolve()
    if Path(git(repo, "rev-parse", "--show-toplevel").strip()).resolve() != repo:
        parser.error("--repo must be the checkout root")
    files = build(args.source.resolve())
    changed = []
    for relative, data in files.items():
        target = repo / relative
        ensure_plain(target, repo)
        if target.exists() and target.read_bytes().replace(b"\r\n", b"\n") == data:
            continue
        changed.append(relative)
    selection = {p.as_posix() for p in files}
    if args.include_showcase:
        for item in SHOWCASE:
            ensure_plain(repo / item, repo)
            if not (repo / item).is_file():
                parser.error(f"Missing reviewed showcase file {item}")
        selection.update(SHOWCASE)
    audit_repository(repo, files, selection)
    print(f"Validated {len(files)} files in {len(SKILLS)} Skills. {len(changed)} files to update.", flush=True)
    for relative in changed:
        print(relative.as_posix(), flush=True)
    if not (args.apply or args.push):
        return
    dirty = set(git(repo, "diff", "--name-only").splitlines())
    conflict = dirty.intersection(p.as_posix() for p in changed)
    if conflict:
        parser.error("Export would overwrite local edits: " + ", ".join(sorted(conflict)))
    if args.push:
        if git(repo, "diff", "--cached", "--name-only").strip():
            parser.error("The index already has staged changes")
        branch = git(repo, "branch", "--show-current").strip()
        remote_url = git(repo, "remote", "get-url", "--push", "origin").strip()
        if not re.fullmatch(r"(?:https://github\.com/|git@github\.com:)[\w.-]+/[\w.-]+", remote_url):
            parser.error("origin must point to a GitHub repository")
        if not branch or git(repo, "rev-parse", "--abbrev-ref", "@{upstream}").strip() != f"origin/{branch}":
            parser.error("Check out a branch tracking the same branch on origin")
        git(repo, "fetch", "origin", branch)
        head = git(repo, "rev-parse", "HEAD").strip()
        if head != git(repo, "rev-parse", "FETCH_HEAD").strip():
            parser.error("Local branch must match the remote before publishing")
    for relative in changed:
        replace_file(repo / relative, files[relative])
    if args.push:
        # Stage an explicit set, leaving unrelated edits and untracked files alone.
        git(repo, "add", "--", *sorted(selection))
        if not git(repo, "diff", "--cached", "--name-only").strip():
            print("Nothing to publish.")
            return
        git(repo, "diff", "--cached", "--check")
        git(repo, "commit", "-m", "Publish portable Skills and workflow documentation")
        git(repo, "push", "origin", f"HEAD:refs/heads/{branch}")
        print(f"Published {git(repo, 'rev-parse', '--short', 'HEAD').strip()}.")


if __name__ == "__main__":
    main()
