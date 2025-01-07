from setuptools import setup, find_packages

setup(
    name='my_project',
    version='1.0.0',
    description='A data generation project for test automation and performance testing',
    author='Anand Topu',
    author_email='anand_topu@epam.com',
    url='https://github.com/anandtopu/tdm-solutions',
    packages=find_packages(),
    install_requires=[
        'Faker',
        'pydantic',
        'mysql-connector-python',
        'configparser',
        'apache-airflow'
    ],
    entry_points={
        'console_scripts': [
            'generate-data=src.cli:main',
        ],
    },
    classifiers=[
        'Programming Language :: Python :: 3',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
    ],
    python_requires='>=3.6',
)