from setuptools import setup, find_packages

setup(
    name="SystemeBancaire",
    version="1.0.0",
    description="Système de gestion bancaire multi-utilisateurs",
    author="presi",
    packages=find_packages(),
    install_requires=[
        'cryptography>=41.0.7',
    ],
    entry_points={
        'console_scripts': [
            'bank-server=server.main_server:main',
            'bank-client=client.main_client:main',
        ],
    },
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Financial and Insurance Industry',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
    ],
)