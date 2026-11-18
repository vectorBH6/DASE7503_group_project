from setuptools import find_packages
from setuptools import setup

setup(
    name='chassis_interfaces',
    version='0.1.0',
    packages=find_packages(
        include=('chassis_interfaces', 'chassis_interfaces.*')),
)
