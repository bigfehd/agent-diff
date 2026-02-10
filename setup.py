from setuptools import setup, find_packages

setup(
    name="agent-diff",
    version="0.1.0",
    packages=find_packages(),
    entry_points={
        "console_scripts": [
            "agent-diff=agent_diff.cli.main:main"
        ]
    },
)
