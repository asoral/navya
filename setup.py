# -*- coding: utf-8 -*-
from setuptools import setup, find_packages

install_requires = []

from navya import __version__ as version

setup(
	name='navya',
	version=version,
	description='Navya Custom app',
	author='Indictrans',
	author_email='a@gmail.com',
	packages=find_packages(),
	zip_safe=False,
	include_package_data=True,
	install_requires=install_requires
)