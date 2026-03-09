from setuptools import setup

setup(
    name="buildengine",
    version="1.0.0",
    description="Autonomous 9-Phase Build Protocol Runner",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    author="ATLAS (Team Brain)",
    author_email="atlas@teambrain.local",
    license="MIT",
    py_modules=["buildengine"],
    python_requires=">=3.10",
    install_requires=[],
    entry_points={
        "console_scripts": [
            "buildengine=buildengine:main",
        ],
    },
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Build Tools",
        "Topic :: Utilities",
    ],
)
