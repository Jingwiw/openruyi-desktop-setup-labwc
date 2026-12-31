# Personal OBS validation

This is a test spec for the fork, not a new release. Use the upstream
openRuyi SPEC with a tagged source and verified checksum for distribution.
The extra Noctalia and logo build dependencies exercise the installed
validator and real icon path; they are not needed to copy the files.

    git archive --format=tar.gz --prefix=openruyi-desktop-setup-labwc-20261231/ HEAD > ../openruyi-desktop-setup-labwc-20261231.tar.gz

Use the tarball and this spec together in an isolated, unpublished project.
The wrapper, desktop file and target drop-in must ship in the same transaction.
Keep the upstream labwc.desktop. KIWI should select openruyi-labwc.desktop
only after login testing, and stop adding WLR_NO_HARDWARE_CURSORS=1 to
/etc/environment for new images; never erase a user's own override.
