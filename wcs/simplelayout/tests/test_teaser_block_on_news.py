from datetime import datetime
from datetime import timedelta
from ftw.builder import Builder
from ftw.builder import create
from plone import api
from wcs.simplelayout.tests import FunctionalTesting
from wcs.simplelayout.tests.upgrade_testing import UpgradeStepMixin
import pytz
import transaction


ALLOW_TEASER_BLOCK_UPGRADE = '20261224111323'
NEWS_AND_EVENTPAGE_TYPES = ('News', 'EventPage')
ALLOWED_TYPES_BEFORE_THE_FIX = ('teaser_block', 'Block', 'VideoBlock',
                                'FileListingBlock', 'ImageListingBlock')


class TestTeaserBlockTypeConfiguration(FunctionalTesting):

    def test_fresh_install_allows_teaser_blocks_in_news_and_event_pages(self):
        portal_types = api.portal.get_tool('portal_types')
        for portal_type in NEWS_AND_EVENTPAGE_TYPES:
            allowed_types = portal_types[portal_type].allowed_content_types
            self.assertIn(
                'TeaserBlock', allowed_types,
                f'A fresh install must allow teaser blocks in {portal_type}')
            self.assertEqual(
                [],
                [type_id for type_id in allowed_types
                 if portal_types.getTypeInfo(type_id) is None],
                f'{portal_type} must allow only ids of existing types')


class TestTeaserBlockAllowedForEditors(FunctionalTesting):

    def setUp(self):
        super().setUp()
        newsfolder = create(Builder('news folder').titled('News folder'))
        self.news = create(Builder('news')
                           .titled('A news')
                           .within(newsfolder))
        eventsfolder = create(Builder('events folder').titled('Events'))
        start = datetime(2027, 1, 5, 10, 0, tzinfo=pytz.utc)
        self.eventpage = create(Builder('eventpage')
                                .titled('An event')
                                .having(start=start,
                                        end=start + timedelta(hours=1))
                                .within(eventsfolder))
        self.grant('Editor')

    def addable_type_ids(self, container):
        """The types the logged-in user may add to a container.

        Args:
            container (plone.dexterity.content.Container): The page.

        Returns:
            list: The type ids, in the order of the container's FTI.
        """
        return [fti.getId() for fti in container.allowedContentTypes()]

    def test_editor_may_add_teaser_blocks_to_a_news_item(self):
        self.assertIn(
            'TeaserBlock', self.addable_type_ids(self.news),
            'An editor must be able to add a teaser block to a news item')

    def test_editor_may_add_teaser_blocks_to_an_event_page(self):
        self.assertIn(
            'TeaserBlock', self.addable_type_ids(self.eventpage),
            'An editor must be able to add a teaser block to an event page')


class TestAllowTeaserBlockUpgrade(UpgradeStepMixin, FunctionalTesting):

    def setUp(self):
        super().setUp()
        self.portal_types = api.portal.get_tool('portal_types')
        self.portal_types['News'].manage_changeProperties(
            title='Meldung',
            allowed_content_types=ALLOWED_TYPES_BEFORE_THE_FIX
            + ('NewsListingBlock',))
        self.portal_types['EventPage'].manage_changeProperties(
            allowed_content_types=tuple(
                type_id for type_id in ALLOWED_TYPES_BEFORE_THE_FIX
                if type_id != 'VideoBlock'))
        transaction.commit()

    def allowed_types(self, portal_type):
        """The allowed content types of a type.

        Args:
            portal_type (str): The type id.

        Returns:
            tuple: The ids of the types it allows.
        """
        return self.portal_types[portal_type].allowed_content_types

    def other_properties(self, portal_type):
        """The properties of a type besides its allowed content types.

        Args:
            portal_type (str): The type id.

        Returns:
            dict: The property values by property id.
        """
        return {property_id: value for property_id, value
                in self.portal_types[portal_type].propertyItems()
                if property_id != 'allowed_content_types'}

    def test_upgrade_replaces_the_unknown_id_by_teaser_block(self):
        self.run_upgrade_step(ALLOW_TEASER_BLOCK_UPGRADE)

        for portal_type in NEWS_AND_EVENTPAGE_TYPES:
            self.assertIn(
                'TeaserBlock', self.allowed_types(portal_type),
                f'The upgrade must allow teaser blocks in {portal_type}')
            self.assertNotIn(
                'teaser_block', self.allowed_types(portal_type),
                f'The upgrade must remove the unknown id teaser_block '
                f'from {portal_type}')

    def test_upgrade_keeps_types_added_or_removed_through_the_web(self):
        self.run_upgrade_step(ALLOW_TEASER_BLOCK_UPGRADE)

        self.assertIn(
            'NewsListingBlock', self.allowed_types('News'),
            'The upgrade must keep a type added to News through the web')
        self.assertNotIn(
            'VideoBlock', self.allowed_types('EventPage'),
            'The upgrade must not restore a type removed from EventPage '
            'through the web')

    def test_upgrade_changes_no_other_property_of_the_types(self):
        properties_before = {portal_type: self.other_properties(portal_type)
                             for portal_type in NEWS_AND_EVENTPAGE_TYPES}

        self.run_upgrade_step(ALLOW_TEASER_BLOCK_UPGRADE)

        for portal_type in NEWS_AND_EVENTPAGE_TYPES:
            self.assertEqual(
                properties_before[portal_type],
                self.other_properties(portal_type),
                f'The upgrade must change only the allowed types of '
                f'{portal_type}, and keep e.g. a title changed through '
                f'the web')
