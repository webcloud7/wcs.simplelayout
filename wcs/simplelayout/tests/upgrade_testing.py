from collective.ftw.upgrade.interfaces import IExecutioner
from plone import api
import transaction


class UpgradeStepMixin:
    """Upgrade step helpers for ``FunctionalTesting`` subclasses.

    Attributes:
        profile_id (str): The profile whose upgrade steps the mixin runs.
    """

    profile_id = 'wcs.simplelayout:default'

    def run_upgrade_step(self, version):
        """Run an upgrade step as ``@@manage-upgrades`` does and commit its
        changes.

        The step runs even when the site marks it as installed, as a fresh
        install does for every step of the profile.

        Args:
            version (str): The destination version of the step, the
                timestamp of its directory, e.g. ``'20220930112415'``.

        Returns:
            None

        Raises:
            collective.ftw.upgrade.exceptions.UpgradeNotFound: If the
                profile has no step of that version.
        """
        executioner = IExecutioner(api.portal.get_tool('portal_setup'))
        executioner.install_upgrades_by_api_ids(f'{version}@{self.profile_id}')
        transaction.commit()
