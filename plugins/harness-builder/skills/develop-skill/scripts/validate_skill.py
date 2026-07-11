#!/usr/bin/env python3
"""验证自包含 Codex Skill Package 的确定性结构契约。"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import unquote


NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n(.*)\Z", re.DOTALL)
YAML_FIELD_RE = re.compile(r"^([A-Za-z0-9_-]+):(?:\s+(.*?))?\s*$")
YAML_LIST_FIELD_RE = re.compile(r"^-\s+([A-Za-z0-9_-]+):\s+(.+?)\s*$")
IMPLICIT_TYPE_RE = re.compile(
    r"^(?:"
    r"~|null|yes|no|on|off|"
    r"[-+]?(?:0|[1-9][0-9_]*)(?:\.[0-9_]*)?(?:[eE][-+]?[0-9_]+)?|"
    r"[-+]?0[xX][0-9a-fA-F_]+|[-+]?0[oO][0-7_]+|[-+]?0[bB][01_]+|"
    r"[-+]?(?:\.inf|\.nan)|"
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}(?:[Tt ].*)?"
    r")$",
    re.IGNORECASE,
)
RESOURCE_NAMES = ("scripts", "references", "assets")


@dataclass(frozen=True)
class Finding:
    code: str
    path: str
    message: str


def relative(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root)) or "."
    except ValueError:
        return str(path)


def parse_yaml_scalar(raw: str) -> object:
    """解析本项目需要的严格 YAML 标量子集。"""
    value = raw.strip()
    if not value:
        raise ValueError("标量不能为空")
    if value.startswith('"'):
        parsed = json.loads(value)
        if not isinstance(parsed, str):
            raise ValueError("双引号标量必须是字符串")
        return parsed
    if value.startswith("'"):
        if not value.endswith("'") or len(value) < 2:
            raise ValueError("单引号字符串没有闭合")
        inner = value[1:-1]
        index = 0
        while index < len(inner):
            if inner[index] != "'":
                index += 1
                continue
            if index + 1 >= len(inner) or inner[index + 1] != "'":
                raise ValueError("单引号字符串中的引号必须写成两个连续单引号")
            index += 2
        return inner.replace("''", "'")
    if value.lower() in {"true", "false"}:
        return value.lower() == "true"
    if IMPLICIT_TYPE_RE.fullmatch(value):
        raise ValueError("可能被 YAML 解析为非字符串，必须使用引号")
    if ": " in value or " #" in value or value[0] in "-?:,[]{}#&*!|>'\"%@`":
        raise ValueError("存在需要引号包裹的 YAML 字符")
    return value


def parse_frontmatter(
    text: str, path: Path, root: Path
) -> tuple[dict[str, object], str, list[Finding]]:
    findings: list[Finding] = []
    match = FRONTMATTER_RE.match(text)
    if not match:
        return (
            {},
            "",
            [
                Finding(
                    "frontmatter.missing",
                    relative(path, root),
                    "缺少合法的 YAML Frontmatter。",
                )
            ],
        )

    fields: dict[str, object] = {}
    for line_number, line in enumerate(match.group(1).splitlines(), start=2):
        if not line.strip():
            continue
        if line.startswith((" ", "\t")):
            findings.append(
                Finding(
                    "frontmatter.syntax",
                    relative(path, root),
                    f"第 {line_number} 行不允许缩进。",
                )
            )
            continue
        field_match = YAML_FIELD_RE.match(line)
        if not field_match:
            findings.append(
                Finding(
                    "frontmatter.syntax",
                    relative(path, root),
                    f"无法解析 Frontmatter 行：{line}",
                )
            )
            continue
        key, raw_value = field_match.groups()
        if key in fields:
            findings.append(
                Finding(
                    "frontmatter.duplicate",
                    relative(path, root),
                    f"Frontmatter 字段重复：{key}",
                )
            )
            continue
        try:
            fields[key] = parse_yaml_scalar(raw_value or "")
        except (json.JSONDecodeError, ValueError) as error:
            findings.append(
                Finding(
                    "frontmatter.scalar",
                    relative(path, root),
                    f"第 {line_number} 行不是受支持的 YAML 标量：{error}",
                )
            )
    return fields, match.group(2), findings


def validate_skill_md(root: Path) -> list[Finding]:
    path = root / "SKILL.md"
    if not path.is_file():
        return [Finding("skill.missing", "SKILL.md", "缺少 SKILL.md。")]
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return [Finding("skill.encoding", "SKILL.md", "SKILL.md 必须使用 UTF-8。")]

    fields, body, findings = parse_frontmatter(text, path, root)
    allowed = {"name", "description"}
    missing = sorted(allowed - fields.keys())
    extra = sorted(fields.keys() - allowed)
    for key in missing:
        findings.append(
            Finding("frontmatter.required", "SKILL.md", f"缺少 Frontmatter 字段：{key}")
        )
    for key in extra:
        findings.append(
            Finding(
                "frontmatter.extra", "SKILL.md", f"不支持的 Frontmatter 字段：{key}"
            )
        )

    name_value = fields.get("name", "")
    name = name_value if isinstance(name_value, str) else ""
    if name_value and not isinstance(name_value, str):
        findings.append(Finding("name.type", "SKILL.md", "name 必须是字符串。"))
    if name != root.name:
        findings.append(
            Finding(
                "name.mismatch",
                "SKILL.md",
                f"name={name!r} 与目录名 {root.name!r} 不一致。",
            )
        )
    if not NAME_RE.fullmatch(name) or len(name) > 64:
        findings.append(
            Finding(
                "name.invalid", "SKILL.md", "name 必须是不超过 64 字符的 kebab-case。"
            )
        )

    description_value = fields.get("description", "")
    description = description_value if isinstance(description_value, str) else ""
    if description_value and not isinstance(description_value, str):
        findings.append(
            Finding("description.type", "SKILL.md", "description 必须是字符串。")
        )
    if not description:
        findings.append(
            Finding("description.empty", "SKILL.md", "description 不能为空。")
        )
    if "[" + "TODO:" in description.upper():
        findings.append(
            Finding("placeholder.todo", "SKILL.md", "description 包含 TODO 占位符。")
        )

    body_without_comments = re.sub(r"<!--.*?-->", "", body, flags=re.DOTALL)
    outside_fence = True
    candidate_lines: list[str] = []
    for line in body_without_comments.splitlines():
        stripped = line.strip()
        if stripped.startswith(("```", "~~~")):
            outside_fence = not outside_fence
            continue
        if outside_fence:
            candidate_lines.append(line)
    meaningful_lines = [
        line.strip()
        for line in candidate_lines
        if line.strip()
        and not line.lstrip().startswith("#")
        and not re.fullmatch(r"[-*_]{3,}", line.strip())
    ]
    if not meaningful_lines:
        findings.append(
            Finding("body.empty", "SKILL.md", "正文只有标题或为空，仍是草稿。")
        )
    return findings


def parse_openai_yaml(
    text: str, rel: str
) -> tuple[dict[str, dict[str, object]], list[Finding]]:
    """解析 openai.yaml 中需要验证的顶层块和两空格字段。"""
    sections: dict[str, dict[str, object]] = {}
    findings: list[Finding] = []
    current_section: str | None = None
    dependency_tools_declared = False
    dependency_tool_active = False
    dependency_tools: list[dict[str, object]] = []

    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if "\t" in line:
            findings.append(
                Finding("openai.syntax", rel, f"第 {line_number} 行不得使用 Tab 缩进。")
            )
            continue
        indent = len(line) - len(line.lstrip(" "))
        stripped = line.strip()
        if indent == 0:
            match = YAML_FIELD_RE.match(stripped)
            if not match or match.group(2):
                findings.append(
                    Finding(
                        "openai.syntax", rel, f"第 {line_number} 行必须是顶层映射块。"
                    )
                )
                current_section = None
                continue
            current_section = match.group(1)
            dependency_tool_active = False
            if current_section in sections:
                findings.append(
                    Finding("openai.duplicate", rel, f"顶层块重复：{current_section}")
                )
            sections.setdefault(current_section, {})
            if current_section not in {"interface", "policy", "dependencies"}:
                findings.append(
                    Finding(
                        "openai.top_level", rel, f"不支持的顶层块：{current_section}"
                    )
                )
            continue
        if indent == 2 and current_section:
            match = YAML_FIELD_RE.match(stripped)
            if not match:
                findings.append(
                    Finding("openai.syntax", rel, f"无法解析第 {line_number} 行。")
                )
                continue
            key, raw_value = match.groups()
            if current_section == "dependencies":
                if key != "tools" or raw_value:
                    findings.append(
                        Finding(
                            "openai.dependencies",
                            rel,
                            f"第 {line_number} 行只支持空值 tools: 映射。",
                        )
                    )
                elif dependency_tools_declared:
                    findings.append(
                        Finding(
                            "openai.duplicate",
                            rel,
                            "dependencies.tools 重复。",
                        )
                    )
                else:
                    dependency_tools_declared = True
                dependency_tool_active = False
                continue
            if current_section not in {"interface", "policy"}:
                continue
            if key in sections[current_section]:
                findings.append(
                    Finding("openai.duplicate", rel, f"{current_section}.{key} 重复。")
                )
                continue
            try:
                sections[current_section][key] = parse_yaml_scalar(raw_value or "")
            except (json.JSONDecodeError, ValueError) as error:
                findings.append(
                    Finding(
                        "openai.scalar",
                        rel,
                        f"第 {line_number} 行不是受支持的 YAML 标量：{error}",
                    )
                )
            continue
        if (
            indent == 4
            and current_section == "dependencies"
            and dependency_tools_declared
        ):
            match = YAML_LIST_FIELD_RE.match(stripped)
            if not match:
                findings.append(
                    Finding(
                        "openai.dependencies",
                        rel,
                        f"第 {line_number} 行必须开始一个工具项。",
                    )
                )
                dependency_tool_active = False
                continue
            key, raw_value = match.groups()
            tool: dict[str, object] = {}
            dependency_tools.append(tool)
            try:
                tool[key] = parse_yaml_scalar(raw_value)
            except (json.JSONDecodeError, ValueError) as error:
                findings.append(
                    Finding(
                        "openai.scalar",
                        rel,
                        f"第 {line_number} 行不是受支持的 YAML 标量：{error}",
                    )
                )
            dependency_tool_active = True
            continue
        if indent == 6 and current_section == "dependencies" and dependency_tool_active:
            match = YAML_FIELD_RE.match(stripped)
            if not match or not match.group(2):
                findings.append(
                    Finding(
                        "openai.dependencies",
                        rel,
                        f"无法解析第 {line_number} 行的工具字段。",
                    )
                )
                continue
            key, raw_value = match.groups()
            tool = dependency_tools[-1]
            if key in tool:
                findings.append(
                    Finding("openai.dependencies", rel, f"工具字段重复：{key}")
                )
                continue
            try:
                tool[key] = parse_yaml_scalar(raw_value)
            except (json.JSONDecodeError, ValueError) as error:
                findings.append(
                    Finding(
                        "openai.scalar",
                        rel,
                        f"第 {line_number} 行不是受支持的 YAML 标量：{error}",
                    )
                )
            continue
        if current_section in {"interface", "policy", "dependencies"}:
            findings.append(
                Finding(
                    "openai.hierarchy",
                    rel,
                    f"第 {line_number} 行在 {current_section} 中使用了不支持的层级。",
                )
            )
    if "dependencies" in sections:
        if not dependency_tools_declared or not dependency_tools:
            findings.append(
                Finding(
                    "openai.dependencies",
                    rel,
                    "dependencies.tools 必须包含至少一个工具项。",
                )
            )
        allowed_tool_fields = {"type", "value", "description", "transport", "url"}
        for index, tool in enumerate(dependency_tools, start=1):
            for field in sorted(tool.keys() - allowed_tool_fields):
                findings.append(
                    Finding(
                        "openai.dependencies",
                        rel,
                        f"第 {index} 个工具包含不支持的字段：{field}",
                    )
                )
            if tool.get("type") != "mcp":
                findings.append(
                    Finding(
                        "openai.dependencies",
                        rel,
                        f"第 {index} 个工具的 type 必须是字符串 mcp。",
                    )
                )
            value = tool.get("value")
            if not isinstance(value, str) or not value:
                findings.append(
                    Finding(
                        "openai.dependencies",
                        rel,
                        f"第 {index} 个工具必须包含非空字符串 value。",
                    )
                )
            for field in ("description", "transport", "url"):
                field_value = tool.get(field)
                if field_value is not None and (
                    not isinstance(field_value, str) or not field_value
                ):
                    findings.append(
                        Finding(
                            "openai.dependencies",
                            rel,
                            f"第 {index} 个工具的 {field} 必须是非空字符串。",
                        )
                    )
    return sections, findings


def validate_openai_yaml(root: Path) -> list[Finding]:
    path = root / "agents" / "openai.yaml"
    rel = "agents/openai.yaml"
    if not path.is_file():
        return [Finding("openai.missing", rel, "缺少 agents/openai.yaml。")]
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return [Finding("openai.encoding", rel, "openai.yaml 必须使用 UTF-8。")]

    sections, findings = parse_openai_yaml(text, rel)
    interface = sections.get("interface", {})
    policy = sections.get("policy", {})
    if "interface" not in sections:
        findings.append(Finding("openai.interface", rel, "缺少 interface 块。"))
    for key in ("display_name", "short_description", "default_prompt"):
        value = interface.get(key)
        if not isinstance(value, str) or not value:
            findings.append(
                Finding("openai.required", rel, f"interface.{key} 缺少或留空。")
            )
        elif "[" + "TODO:" in value.upper():
            findings.append(
                Finding("placeholder.todo", rel, f"interface.{key} 包含 TODO 占位符。")
            )

    short_description = interface.get("short_description")
    if isinstance(short_description, str) and not 25 <= len(short_description) <= 64:
        findings.append(
            Finding(
                "openai.short_description",
                rel,
                "short_description 必须为 25–64 个字符。",
            )
        )
    default_prompt = interface.get("default_prompt")
    if not isinstance(default_prompt, str) or f"${root.name}" not in default_prompt:
        findings.append(
            Finding(
                "openai.default_prompt",
                rel,
                f"default_prompt 必须显式包含 ${root.name}。",
            )
        )
    implicit = policy.get("allow_implicit_invocation")
    if not isinstance(implicit, bool):
        findings.append(
            Finding(
                "openai.policy",
                rel,
                "必须在 policy 中显式设置 allow_implicit_invocation: true 或 false。",
            )
        )
    return findings


def markdown_target(raw_target: str) -> str:
    target = raw_target.strip()
    if target.startswith("<") and ">" in target:
        target = target[1 : target.index(">")]
    else:
        target = target.split(maxsplit=1)[0]
    return target.split("#", 1)[0]


def extract_markdown_targets(text: str) -> list[str]:
    """提取允许嵌套括号的 Markdown 行内链接目标。"""
    targets: list[str] = []
    cursor = 0
    while True:
        start = text.find("](", cursor)
        if start < 0:
            return targets
        index = start + 2
        depth = 1
        escaped = False
        while index < len(text):
            character = text[index]
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == "(":
                depth += 1
            elif character == ")":
                depth -= 1
                if depth == 0:
                    targets.append(text[start + 2 : index])
                    cursor = index + 1
                    break
            index += 1
        else:
            cursor = start + 2


def validate_links(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for markdown in root.rglob("*.md"):
        try:
            text = markdown.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            findings.append(
                Finding(
                    "markdown.encoding",
                    relative(markdown, root),
                    "Markdown 文件必须使用 UTF-8。",
                )
            )
            continue
        except OSError as error:
            findings.append(
                Finding(
                    "markdown.unreadable",
                    relative(markdown, root),
                    f"Markdown 文件无法读取：{error}",
                )
            )
            continue
        for raw_target in extract_markdown_targets(text):
            target = markdown_target(raw_target)
            if not target or re.match(r"^(?:https?://|mailto:)", target):
                continue
            try:
                resolved = (markdown.parent / unquote(target)).resolve()
            except (OSError, RuntimeError) as error:
                findings.append(
                    Finding(
                        "link.invalid",
                        relative(markdown, root),
                        f"本地链接无法解析：{raw_target}（{error}）",
                    )
                )
                continue
            try:
                resolved.relative_to(root)
            except ValueError:
                findings.append(
                    Finding(
                        "link.external_path",
                        relative(markdown, root),
                        f"本地链接逃出 Skill Package：{raw_target}",
                    )
                )
                continue
            if not resolved.exists():
                findings.append(
                    Finding(
                        "link.broken",
                        relative(markdown, root),
                        f"本地链接不存在：{raw_target}",
                    )
                )
    return findings


def validate_resources(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for resource in RESOURCE_NAMES:
        directory = root / resource
        if directory.is_dir() and not any(directory.iterdir()):
            findings.append(
                Finding(
                    "resource.empty", resource, "资源目录为空，应删除或填入必要内容。"
                )
            )

    for path in root.rglob("*"):
        if path.is_symlink():
            try:
                link_target = path.readlink()
            except OSError as error:
                findings.append(
                    Finding(
                        "symlink.invalid",
                        relative(path, root),
                        f"无法读取符号链接：{error}",
                    )
                )
                continue
            if link_target.is_absolute():
                findings.append(
                    Finding(
                        "symlink.absolute",
                        relative(path, root),
                        "符号链接必须使用相对目标。",
                    )
                )
            try:
                exists = path.exists()
                resolved = path.resolve()
            except (OSError, RuntimeError) as error:
                findings.append(
                    Finding(
                        "symlink.invalid",
                        relative(path, root),
                        f"符号链接无法解析：{error}",
                    )
                )
                continue
            if not exists:
                findings.append(
                    Finding(
                        "symlink.broken", relative(path, root), "符号链接目标不存在。"
                    )
                )
            try:
                resolved.relative_to(root)
            except ValueError:
                findings.append(
                    Finding(
                        "symlink.external",
                        relative(path, root),
                        "符号链接指向 Package 外部。",
                    )
                )
        if path.is_file() and path.suffix.lower() in {
            ".md",
            ".yaml",
            ".yml",
            ".json",
            ".txt",
            ".py",
            ".sh",
        }:
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            placeholder_marker = "[" + "TODO:"
            if placeholder_marker in text.upper():
                findings.append(
                    Finding(
                        "placeholder.todo",
                        relative(path, root),
                        "文件包含未完成的 TODO 占位标记。",
                    )
                )
        if path.is_file() and path.suffix == ".py":
            try:
                source = path.read_text(encoding="utf-8")
                compile(source, str(path), "exec")
            except SyntaxError as error:
                findings.append(
                    Finding(
                        "script.python_syntax",
                        relative(path, root),
                        f"Python 语法错误：{error.msg}（第 {error.lineno} 行）",
                    )
                )
    return findings


def validate(root: Path) -> list[Finding]:
    if not root.exists() or not root.is_dir():
        return [Finding("package.missing", str(root), "目标不存在或不是目录。")]
    findings = []
    findings.extend(validate_skill_md(root))
    findings.extend(validate_openai_yaml(root))
    findings.extend(validate_links(root))
    findings.extend(validate_resources(root))
    return sorted(findings, key=lambda item: (item.path, item.code, item.message))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_package", type=Path, help="待验证的 Skill Package 目录")
    parser.add_argument("--json", action="store_true", help="输出机器可读 JSON")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    root = args.skill_package.expanduser().resolve()
    findings = validate(root)
    if args.json:
        print(
            json.dumps(
                {
                    "valid": not findings,
                    "package": str(root),
                    "findings": [asdict(item) for item in findings],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    elif findings:
        for item in findings:
            print(f"ERROR [{item.code}] {item.path}: {item.message}")
        print(f"FAILED: {len(findings)} 个问题")
    else:
        print(f"OK: {root}")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
