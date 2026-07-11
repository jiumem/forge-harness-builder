#!/usr/bin/env python3
"""原子化创建最小 Codex Skill Package 骨架。"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path


NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
RESOURCE_NAMES = ("scripts", "references", "assets")


def yaml_string(value: str) -> str:
    """JSON 双引号字符串也是合法 YAML 标量。"""
    return json.dumps(value, ensure_ascii=False)


def parse_resources(raw: str) -> list[str]:
    if not raw:
        return []
    resources = [item.strip() for item in raw.split(",") if item.strip()]
    invalid = sorted(set(resources) - set(RESOURCE_NAMES))
    if invalid:
        raise argparse.ArgumentTypeError(
            f"不支持的资源目录：{', '.join(invalid)}；允许值：{', '.join(RESOURCE_NAMES)}"
        )
    return list(dict.fromkeys(resources))


def validate_arguments(args: argparse.Namespace) -> None:
    if not NAME_RE.fullmatch(args.name) or len(args.name) > 64:
        raise ValueError("Skill 名称必须是不超过 64 字符的 kebab-case。")
    for field in ("description", "display_name", "short_description", "default_prompt"):
        value = getattr(args, field)
        if not value.strip():
            raise ValueError(f"--{field.replace('_', '-')} 不能为空。")
        if "\n" in value or "\r" in value:
            raise ValueError(f"--{field.replace('_', '-')} 必须是单行文本。")
        if "[" + "TODO:" in value.upper():
            raise ValueError(
                f"--{field.replace('_', '-')} 不得包含未完成的 TODO 占位标记。"
            )
    if not 25 <= len(args.short_description.strip()) <= 64:
        raise ValueError("--short-description 必须为 25–64 个字符。")
    if f"${args.name}" not in args.default_prompt:
        raise ValueError(f"--default-prompt 必须显式包含 ${args.name}。")


def render_skill_md(args: argparse.Namespace) -> str:
    return (
        "---\n"
        f"name: {args.name}\n"
        f"description: {yaml_string(args.description.strip())}\n"
        "---\n\n"
        f"# {args.display_name.strip()}\n"
    )


def render_openai_yaml(args: argparse.Namespace) -> str:
    implicit = "true" if args.allow_implicit else "false"
    return (
        "interface:\n"
        f"  display_name: {yaml_string(args.display_name.strip())}\n"
        f"  short_description: {yaml_string(args.short_description.strip())}\n"
        f"  default_prompt: {yaml_string(args.default_prompt.strip())}\n"
        "policy:\n"
        f"  allow_implicit_invocation: {implicit}\n"
    )


def build_package(args: argparse.Namespace) -> Path:
    parent = args.path.expanduser().resolve()
    if not parent.exists() or not parent.is_dir():
        raise ValueError(f"目标父目录不存在或不是目录：{parent}")

    target = parent / args.name
    if target.exists():
        raise FileExistsError(f"目标已经存在，拒绝覆盖：{target}")

    temp_dir = Path(tempfile.mkdtemp(prefix=f".{args.name}-", dir=parent))
    try:
        (temp_dir / "SKILL.md").write_text(render_skill_md(args), encoding="utf-8")
        agents_dir = temp_dir / "agents"
        agents_dir.mkdir()
        (agents_dir / "openai.yaml").write_text(
            render_openai_yaml(args), encoding="utf-8"
        )
        for resource in args.resources:
            (temp_dir / resource).mkdir()
        temp_dir.rename(target)
    except Exception:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise
    return target


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="不超过 64 字符的 kebab-case Skill 名称")
    parser.add_argument(
        "--path", required=True, type=Path, help="承载 Skill Package 的父目录"
    )
    parser.add_argument(
        "--description", required=True, help="SKILL.md Frontmatter Description"
    )
    parser.add_argument("--display-name", required=True, help="界面显示名称")
    parser.add_argument("--short-description", required=True, help="界面短描述")
    parser.add_argument(
        "--default-prompt", required=True, help="必须包含 $skill-name 的默认 Prompt"
    )
    parser.add_argument(
        "--resources",
        default=[],
        type=parse_resources,
        help="按需创建的逗号分隔目录：scripts,references,assets",
    )
    parser.add_argument(
        "--allow-implicit",
        action="store_true",
        help="允许模型隐式调用；默认生成 User-invoked Skill",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        validate_arguments(args)
        target = build_package(args)
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
