#!/usr/bin/python3.9

from pathlib import Path
from typing import Optional

from utils import util_subproc

_INPUT_SERVICES_ENABLE="input.services.enable.txt"
_INPUT_SERVICES_DISABLE="input.services.disable.txt"

def step_services_enable(path_bdir:Path):

	# Enable services

	fpath_in=path_bdir.joinpath(_INPUT_SERVICES_ENABLE)
	if not fpath_in.is_file():
		return

	services=[]
	with open(fpath_in,"r") as f:
		for line in f.readlines():
			line_ok=line.strip()
			if len(line_ok)==0:
				continue
			print(line_ok)
			if line_ok.startswith("#"):
				continue
			if ":" in line_ok:
				continue
			if " " in line_ok:
				continue
			if ")" in line_ok:
				continue
			if "(" in line_ok:
				continue
			if "[" in line_ok:
				continue
			if "]" in line_ok:
				continue
			if "," in line_ok:
				continue
			if ";" in line_ok:
				continue
			if line_ok in services:
				continue
			services.append(line_ok)

	path_root=str(path_bdir.joinpath("build"))

	for item in services:

		result=util_subproc(
			[
				"systemctl",
				f"--root=\"{path_root}\"",
				"enable",
				item
			],
			verbose=True
		)
		if not result[0]==0:
			print(result[1])
			print(result[2])
			continue

		print("ENABLED:",item)

def step_services_disable(path_bdir:Path):

	# disable services

	fpath_in=path_bdir.joinpath(_INPUT_SERVICES_DISABLE)
	if not fpath_in.is_file():
		return

	services=[]
	with open(fpath_in,"r") as f:
		for line in f.readlines():
			line_ok=line.strip()
			if len(line_ok)==0:
				continue
			if line_ok.startswith("#"):
				continue
			if ":" in line_ok:
				continue
			if " " in line_ok:
				continue
			if ")" in line_ok:
				continue
			if "(" in line_ok:
				continue
			if "[" in line_ok:
				continue
			if "]" in line_ok:
				continue
			if "," in line_ok:
				continue
			if ";" in line_ok:
				continue
			if line_ok in services:
				continue
			services.append(line_ok)

	path_root=str(path_bdir.joinpath("build"))

	for item in services:

		result=util_subproc(
			[
				"systemctl",
				f"--root=\"{path_root}\"",
				"disable",
				item
			]
		)
		if not result[0]==0:
			print(result[0])
			print(result[1])
			print(result[2])
			continue

		print("DISABLED:",item)

if __name__=="__main__":

	from sys import argv as sys_argv

	verbose=True

	basedir:Path=Path(sys_argv[0]).parent.resolve()

	projdir:Optional[Path]=None
	if len(sys_argv)==2:
		projdir=Path(sys_argv[1]).resolve()
		projdir.mkdir(exist_ok=True)
	if projdir is None:
		projdir=basedir

	step_services_enable(projdir)

	step_services_disable(projdir)
