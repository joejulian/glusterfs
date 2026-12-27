"""Exercise glusterd's template lookup before a geo-rep session exists."""

import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def check_state_file(source):
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        daemon = root / "syncdaemon"
        shutil.copytree(source / "syncdaemon", daemon)
        work = root / "work"
        template = work / "geo-replication" / "gsyncd_template.conf"
        template.parent.mkdir(parents=True)
        template.touch()
        config = root / "glusterfs"
        config.mkdir()
        log = root / "log"
        (log / "geo-replication").mkdir(parents=True)

        # Render the two configure templates into an isolated installation.
        settings = (daemon / "conf.py.in").read_text()
        settings = settings.replace("@SYSCONF_DIR@", tmp)
        settings = settings.replace("@GLUSTERD_WORKDIR@", str(work))
        settings = settings.replace("@GLUSTERFS_LIBEXECDIR@", "/usr/libexec")
        settings = settings.replace("@localstatedir@", "/var")
        (daemon / "conf.py").write_text(settings)
        defaults = (source / "gsyncd.conf.in").read_text()
        defaults = defaults.replace("@GLUSTERD_WORKDIR@", str(work))
        defaults = defaults.replace("@SBIN_DIR@", "/usr/sbin")
        defaults = defaults.replace("/var/log/glusterfs", str(log))
        (config / "gsyncd.conf").write_text(defaults)

        result = subprocess.run(
            [sys.executable, str(daemon / "gsyncd.py"), "-c", str(template),
             "--iprefix=/usr/share", ":primary", "localhost::secondary",
             "--config-get-all"],
            check=True, stdout=subprocess.PIPE, text=True, timeout=30)
        expected = template.parent / "primary_localhost_secondary" / "monitor.status"
        lines = [line for line in result.stdout.splitlines()
                 if line.startswith("state_file:")]
        if lines != ["state_file:" + str(expected)]:
            raise AssertionError(f"expected state_file:{expected}, got {lines}")
        print(lines[0])


if __name__ == "__main__":
    check_state_file(Path(sys.argv[1]))
