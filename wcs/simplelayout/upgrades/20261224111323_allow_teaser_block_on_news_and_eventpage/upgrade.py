from collective.ftw.upgrade import UpgradeStep


class AllowTeaserBlockOnNewsAndEventpage(UpgradeStep):
    """Allow teaser block on news and eventpage.
    """

    def __call__(self):
        self.install_upgrade_profile()
