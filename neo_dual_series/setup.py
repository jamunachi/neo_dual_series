from setuptools import setup, find_packages

setup(
    name="neo_dual_series",
    version="0.2.0",
    description="Separate numbering for Draft vs Submitted docs in Frappe/ERPNext",
    author="Neotec Integrated Solutions",
    author_email="support@neotec.sa",
    license="MIT",
    packages=find_packages(),
    include_package_data=True,
    zip_safe=False,
    install_requires=[],
)
