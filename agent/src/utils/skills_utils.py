from pathlib import Path
from langchain_core.tools import tool


class SkillsUtils:
    def __init__(self):
        self.skills_dir = Path(__file__).resolve().parents[1] / "skills"

    def get_skills_index(self) -> str:
        lines = ["Available skills (call load_skill(skill_name) when relevant):"]
        for skill_file in self.skills_dir.glob("*/SKILL.md"):
            name = skill_file.parent.name
            desc = ""
            for line in skill_file.read_text(encoding="utf-8").splitlines():
                if line.startswith("description:"):
                    desc = line.split("description:", 1)[1].strip()
                    break
            lines.append(f"- {name}: {desc}")
        return "\n".join(lines)

    def get_tool(self):
        skills_dir = self.skills_dir

        @tool
        def load_skill(skill_name: str) -> str:
            """Load full instructions for a skill by name."""
            path = skills_dir / skill_name / "SKILL.md"
            if not path.exists():
                return f"Skill '{skill_name}' not found."
            return path.read_text(encoding="utf-8")

        return load_skill