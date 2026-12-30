# Presets for Nix-nas

Tested descriptions of applications for [Nix-nas](https://github.com/TheDirepack/Nix-nas). A NAS downloads the list [`index.json`](index.json) and the one preset that you choose, so this repository can grow without making a NAS larger. A new preset needs no update of the NAS.

Install one in Cockpit under **Applications → Add from a preset**, or on the NAS:

```bash
sudo nas-preset list
sudo nas-preset install immich
```

A preset of your own needs no place in this repository: `nas-preset install` and Cockpit also take a file or an `https://` link to one.

The NAS shows what a preset asks for before it installs anything. The copy on your NAS is yours; a newer preset never changes it.

## Write one

A preset is one file, `presets/<id>.yaml`:

```yaml
format: 1
id: example              # the name of the application, and of the file
name: Example
description: One line for the list
category: Media
files:
  service.yaml: |        # the document of the application, with one service named like the id
  compose.yaml: |        # the containers, for an application with more than one
  files/<resource>/<path>: |   # the first files of a storage resource, written only while it is empty
setup:                   # creates the first administrator, if the application asks for one
  user: nas-admin
  requests:              # sent in this order to the application after its first start; each must succeed
    - {method: POST, path: /setup, json: {name: "@USER@", password: "@PASSWORD@"}}
    - {method: POST, path: /login, json: {name: "@USER@", password: "@PASSWORD@"}, keep: {token: access_token}}
after: |                 # what only the administrator can do next, if anything
```

[Managed applications](https://github.com/TheDirepack/Nix-nas/blob/main/docs/src/admin/applications.md) describes `service.yaml`.

1. Start from the official installation of the application, at a released version. Try the containers with `podman run --read-only --cap-drop all --security-opt no-new-privileges` first; that is close to what the NAS does. Add `own-files` and `switch-user` to `sandbox.addCapabilities` only if the log says that they are missing.
2. Name each image with its registry, its version and its digest.
3. Put everything that must survive into storage below `/tank/apps/<id>`. Data that belongs to a backup gets `stateClass: authoritative`, a dataset `tank/nas/apps/<id>/<name>` and `consistency: zfs-snapshot`. Downloads and other files that come back by themselves get `stateClass: cache` and no dataset. Use no named volume, because such an application cannot be updated.
   An application that reads the shares gets a folder below `/tank/shares`, with `access: read`. A new folder there gets the owner and the mode of its parent. The NAS refuses storage in any other place.
4. Add a `readiness` check that fails when the database does not work. It also decides whether an update succeeded.
5. Choose the sign-in:
   - an application that only a browser uses: `auth: {mode: identity}` on a path;
   - an application with its own OpenID Connect, above all one with a phone app: the block `identity` and `mode: upstream`;
   - an application with neither: say in `after` who can open it.

   If the first visitor becomes the administrator, add `setup`. End it with a request that signs in, which proves that the account belongs to the NAS. A request has `path` and, if needed, `method`, `headers`, `json` or `form`, and `keep`, which stores a field of the answer: `keep: {token: access_token}` replaces `@token@` in later requests. `setup.route` names the route if there is more than one.
6. Use a path if the application supports one, otherwise the name `<id>.local`.
7. Write each value that the application needs and nobody must know as `@SECRET@` in `compose.yaml`.

The NAS replaces these defaults and nothing else, so do not invent placeholders:

| In the preset | On the NAS |
| --- | --- |
| `/tank/` | The directory of its data |
| `tank/nas/` | The dataset of its data |
| `<id>.local` | The same on a NAS in `.local`, otherwise `<id>.<name of the NAS>`. An address `https://<id>.local/` also gets the port of the NAS. |
| `@SECRET@` | 64 random hexadecimal digits, the same at each place and after a second attempt |

## Test it

Try the file on a NAS with `sudo nas-preset install ./presets/<id>.yaml`, sign in, and use the application. Say in the pull request what you tried. Then run `./index.py`, which needs PyYAML, and commit the new `index.json`.

The checks of a pull request compile all presets together with the present version of Nix-nas and check their units with the real tools. They refuse an image without a digest and a preset without a readiness check. The list has to match the files.

License: GPL-2.0-or-later, like Nix-nas.
