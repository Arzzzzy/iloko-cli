from setuptools import setup, find_packages

# --- Read the README.md file ---
# This allows the PyPI page to display the markdown content as the description
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()
# --- END NEW ---

setup(
    name="iloko-cli",
    version="1.5.5",  # <-- Change this version number for new releases!
    description="A command-line interpreter for the ILOKO esolang.",
    
    # --- Add the long description from README ---
    long_description=long_description,
    long_description_content_type="text/markdown",
    # --- END NEW ---
    
    author="Christian Andrei",
    packages=find_packages(), # Automatically finds packages in the directory
    entry_points={
        'console_scripts': [
            'iloko = iloko_cli.cli:main', # Creates the 'iloko' terminal command
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires='>=3.6',
)