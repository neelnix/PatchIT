# PatchIt
Make patches for folders containing sub-directories and lots of files.


## Notes
- Uses [xdelta](https://github.com/jmacd/xdelta) patching tool for patch creating and applying.

- Make sure that either the xdelta executable is in the directory from where the script is being ran or the xdelta executable is in path, or else **xdelta not found error will be shown**.

- The size of the patch files depend on how efficiently the source files are chunked, and not the patcher itself.

- Always make sure that the paths passed into the scipt as args are enclosed in quotes.

## Usage
#### For generating patch
```
python patch_gen.py old_dir new_dir patch_output
```

> `old_dir` is path of the *older version* of the directory of which the patch is to be made.
> `new_dir` is path of the *new version* of the directory to which the patch is to be made.
> `patch_output` is the output location of the patch directory **(the patch will be a dir and not a single file)**.

*The files in the `old_dir` will be compared against the files in `new_dir` for creation of the patch*
#### For applying the patch.
```
python patch_apply.py old_dir patch_dir output_dir
```
> `old_dir` is the path of the *older version* of the directory on which the patch is to be applied.
> `patch_dir` is the path of the patch directory, which contains the patch files for upgrading the older version to the new version.
>`output_dir` is the final output directory path. 

**It is to be noted that the patch won't replace the old directory. Thus a new path must to be given to the `output_dir` different from that of the old directory. This will ensure that the data of the old directory is safe incase anything goes wrong.**
**This also means that double the space will be needed for the new version to be created using the patch on the older version, as both the old version and new version will simultaneously exist after the patch is applied.**
