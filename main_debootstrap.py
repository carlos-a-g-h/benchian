#!/usr/bin/python3

from datetime import datetime as Datetime,timezone as Timezone
from pathlib import Path
from typing import Optional,Union
from subprocess import run as sub_run,CompletedProcess

_INPUT_DEBOOTSTRAP="input.debootstrap.txt"
_INPUT_DEBOOTSTRAP_INCLUDE="input.debootstrap.include.txt"
_INPUT_DEBOOTSTRAP_EXCLUDE="input.debootstrap.exclude.txt"

def util_fixstring(
		data_raw:Union[Optional[str],bytes],
		encoding:str="utf-8"
	)->Optional[str]:

	if data_raw is None:
		return None

	data:Optional[str]=None
	is_bytes=isinstance(data_raw,bytes)
	if is_bytes:
		data=data_raw.decode(
			encoding,
			errors="surrogateescape"
		)
	if not is_bytes:
		data=data_raw.strip()

	if len(data)==0:
		return None

	return data

def util_subproc(
		command:list,
		verbose:bool=False,
		test:bool=False,
		encoding:Optional[str]=None
	)->Union[bool,tuple]:

	print("\nRUN:",command)
	if test:
		print(
			"NOT RUNNING THE COMMAND,"
			" JUST PRINTING IT"
		)
		return False

	proc:CompletedProcess=sub_run(
		command,
		capture_output=True,
		encoding=encoding
	)
	result_code=proc.returncode
	result_stdout:Optional[str]=util_fixstring(
		proc.stdout
	)
	result_stderr:Optional[str]=util_fixstring(
		proc.stderr
	)

	ok=(result_code==0)

	if ok and verbose:
		if result_stdout is not None:
			print("STDOUT {")
			print(result_stdout)
			print("} STDOUT")

	if not ok:
		if result_stdout is not None:
			print("STDOUT {")
			print(result_stdout)
			print("} STDOUT")
		if result_stderr is not None:
			print("STDERR {")
			print(result_stderr)
			print("} STDERR")

	return (
		result_code,
		result_stdout,
		result_stderr
	)

def init_debootstrap_get_param(
		path_bdir:Path,
		param:str,
		debug:bool=False
	)->Optional[str]:

	# Grabs a specific parameter from the config file

	fpath_in=path_bdir.joinpath(_INPUT_DEBOOTSTRAP)
	if not fpath_in.is_file():
		raise FileNotFoundError(
			"Missing:"
			f" {_INPUT_DEBOOTSTRAP}"
		)

	prefix=f"{param}:"
	prefix_len=len(prefix)

	result:Optional[str]=None

	with open(fpath_in,"r") as f:
		for line in f.readlines():
			line_ok=line.strip()
			if len(line_ok)==0:
				continue
			if line_ok.startswith("#"):
				continue
			if not line_ok.startswith(prefix):
				continue
			result=line_ok[prefix_len:].strip()

	if debug:
		print(
			f"debootstrap.args.{param}:",
			result
		)

	return result

def init_debootstrap_get_incpkgs(
		path_bdir:Path,
		as_list:bool=False,
		debug:bool=False,
	)->Union[Optional[str],list]:

	# Grabs a custom list of packages to include

	# NOTE:
	# For simplicity, the included packages can be listed in the main config file

	fpath_in=path_bdir.joinpath(_INPUT_DEBOOTSTRAP_INCLUDE)
	if not fpath_in.is_file():
		fpath_in=path_bdir.joinpath(_INPUT_DEBOOTSTRAP)
	if not fpath_in.is_file():
		if as_list:
			return []
		return None
		# raise FileNotFoundError(
		# 	"Missing:"
		# 	f" {_INPUT_DEBOOTSTRAP}"
		# 	f" or {_INPUT_DEBOOTSTRAP_INCLUDE}"
		# )

	inc_lst=[]
	include=""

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
			if line_ok in inc_lst:
				continue
			inc_lst.append(line_ok)
			if not len(include)==0:
				include=f"{include},{line_ok}"
				continue

			include=f"{include}{line_ok}"

	if as_list:
		return inc_lst

	if len(include)==0:
		return None

	if debug:
		print(
			"deboostrap.include:",
			include
		)

	return include

def init_debootstrap_get_excpkgs(
		path_bdir:Path,
		as_list:bool=False,
		debug:bool=False,
	)->Union[Optional[str],list]:

	# Grabs a custom list of packages to exclude

	# NOTE:
	# Excluding packages is not exactly the norm unless there is an issue,
	# therefore, a sepparate file is used for excluding and NEVER the main cfg
	# file

	fpath_in=path_bdir.joinpath(_INPUT_DEBOOTSTRAP_EXCLUDE)
	if not fpath_in.is_file():
		if as_list:
			return []
		return None

	exc_lst=[]
	exclude=""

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
			if line_ok in exc_lst:
				continue
			exc_lst.append(line_ok)
			if not len(exclude)==0:
				exclude=f"{exclude},{line_ok}"
				continue

			exclude=f"{exclude}{line_ok}"

	if as_list:
		return exc_lst

	if len(exclude)==0:
		return None

	if debug:
		print(
			"deboostrap.exclude:",
			exclude
		)

	return exclude

def step_debootstrap(
		path_bdir:Path,
		arg_mirror:str,
		arg_suite:str,
		arg_variant:str,
		arg_include:Optional[str]=None,
		arg_exclude:Optional[str]=None,
		opt_no_check_gpg:bool=False,
		opt_write_script:bool=False,
		debug:bool=False
	)->Union[bool,Path]:

	path_target=path_bdir.joinpath("build")

	path_cachedir=path_bdir.joinpath("cache")
	path_cachedir.mkdir(exist_ok=True,parents=True)

	command=["debootstrap"]

	if opt_no_check_gpg:
		command.append("--no-check-gpg")

	command.extend([
		f"--cache-dir=\"{str(path_cachedir)}\"",
		f"--variant={arg_variant}",
	])

	if arg_include is not None:
		command.append(f"--include={arg_include}")

	if arg_exclude is not None:
		command.append(f"--exclude={arg_exclude}")

	if write_script_only:
		command.extend([
			arg_suite,
			f"\"{str(path_target)}\"",
			f"\"{arg_mirror}\""
		])

	if not write_script_only:
		command.extend([
			arg_suite,
			str(path_target),
			arg_mirror
		])

	if opt_write_script:

		# path_script=path_bdir.joinpath("scripts",f"{pfx}.sh")
		path_script=path_bdir.joinpath("scripts","debootstrap.sh")
		path_script.parent.mkdir(exist_ok=True)

		with open(path_script,"wt") as f:
			f.write("#!/usr/bin/python3\n\n")
			command_str=""
			for part in command:
				command_str=f"{command_str} {part}"

			f.write(f"{command_str.strip()}\n")

		return path_script

	result=util_subproc(
		command,
		verbose=True,
	)

	now:Datetime=Datetime.now(Timezone.utc)
	pfx=f"debootstrap_{now.year}-{now.month}-{now.day}-{now.hour}-{now.minute}"

	if result[1] is not None:
		logfname=f"{pfx}.stdout.log"
		path_log=path_bdir.joinpath("logs",logfname)
		path_log.parent.mkdir(exist_ok=True,parents=True)
		path_log.write_text(result[1])

	if result[2] is not None:
		logfname=f"{pfx}.stderr.log"
		path_log=path_bdir.joinpath("logs",logfname)
		path_log.parent.mkdir(exist_ok=True,parents=True)
		path_log.write_text(result[1])

	if not result[0]==0:
		return False

	return True

if __name__=="__main__":

	from sys import argv as sys_argv

	verbose=True
	do_not_check_gpg_keys=False
	write_script_only=True

	basedir:Path=Path(sys_argv[0]).parent.resolve()

	projdir:Optional[Path]=None
	if len(sys_argv)==2:
		projdir=Path(sys_argv[1]).resolve()
		projdir.mkdir(exist_ok=True)
	if projdir is None:
		projdir=basedir

	debootstrap_variant=init_debootstrap_get_param(
		projdir,"variant",
		debug=verbose
	)
	debootstrap_mirror=init_debootstrap_get_param(
		projdir,"mirror",
		debug=verbose
	)
	debootstrap_suite=init_debootstrap_get_param(
		projdir,"suite",
		debug=verbose
	)
	debootstrap_include=init_debootstrap_get_incpkgs(
		projdir,
		debug=verbose
	)
	debootstrap_exclude=init_debootstrap_get_excpkgs(
		projdir,
		debug=verbose
	)
	result:Union[bool,Path]=step_debootstrap(
		projdir,
		debootstrap_mirror,
		debootstrap_suite,
		debootstrap_variant,
		arg_include=debootstrap_include,
		arg_exclude=debootstrap_exclude,
		opt_no_check_gpg=do_not_check_gpg_keys,
		opt_write_script=write_script_only,
		debug=verbose
	)
	if write_script_only:

		print("GENERATED_SCRIPT",str(result))

		exit(0)

	if not result:
		print("FAILED!")
		exit(1)

	print("ALL GOOD")
