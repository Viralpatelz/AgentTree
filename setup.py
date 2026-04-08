from setuptools import setup, find_packages

setup(
    name="agenttree",
    version="0.1.0",
    description="Map your AI agents into a corporate org chart with Obsidian integration.",
    author="Viral",
    url="https://github.com/Viralpatelz/AgentTree",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "pyyaml>=6.0",
    ],
    entry_points={
        "console_scripts": [
            "agenttree=agenttree.cli:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)
