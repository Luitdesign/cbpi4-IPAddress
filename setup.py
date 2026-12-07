from setuptools import setup

# read the contents of your README file
from os import path
this_directory = path.abspath(path.dirname(__file__))
with open(path.join(this_directory, 'README.md'), encoding='utf-8') as f:
    long_description = f.read()

setup(name='cbpi4-IPAddress',
      version='0.1.0',
      description='CraftBeerPi4 Plugin that shows the IP address of the Pi on the dashboard',
      author='Thomas Luit',
      author_email='',
      url='https://github.com/Luitdesign/cbpi4-IPAddress',
      include_package_data=True,
      package_data={
        # If any package contains *.txt or *.rst files, include them:
      '': ['*.txt', '*.rst', '*.yaml'],
      'cbpi4_IPAddress': ['*','*.txt', '*.rst', '*.yaml']},
      packages=['cbpi4_IPAddress'],
      long_description=long_description,
      long_description_content_type='text/markdown'
     )
