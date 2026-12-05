from ftw.testbrowser import browsing
from plone import api
from plone.app.testing import logout
from wcs.simplelayout.tests import FunctionalTesting
import json
import transaction


TEMPLATE_RECORD = 'wcs.backend.block_template.Block.template'
REPLACE_RECORD = 'wcs.backend.block_template.Block.replace'


class TestBlockTemplateEndpoint(FunctionalTesting):

    def setUp(self):
        super().setUp()
        self.grant('Manager')
        self.endpoint_url = f'{self.portal.absolute_url()}/@block-template/Block'

    def patch(self, browser, payload):
        browser.open(
            self.endpoint_url,
            method='PATCH',
            data=json.dumps(payload),
            headers=self.api_headers,
        )

    def stored(self, record):
        return api.portal.get_registry_record(name=record, default=None)

    @browsing
    def test_get_returns_the_defaults_when_nothing_is_stored(self, browser):
        browser.login().open(self.endpoint_url, headers=self.api_headers)
        result = browser.json

        self.assertEqual(
            self.endpoint_url, result['@id'].replace(':80', ''), 'Unexpected @id'
        )
        self.assertEqual('Block', result['portal_type'], 'Unexpected portal type')
        self.assertEqual('', result['template'], 'Expected an empty template')
        self.assertFalse(result['replace'], 'Expected the template to be appended')

    @browsing
    def test_patch_creates_the_registry_records(self, browser):
        self.assertIsNone(
            self.stored(TEMPLATE_RECORD),
            'Expected no block template record before the first PATCH',
        )

        self.patch(browser.login(), {'template': '<div>Hello</div>', 'replace': True})

        self.assertEqual(204, browser.status_code, 'Expected no content')
        self.assertEqual(
            '<div>Hello</div>',
            self.stored(TEMPLATE_RECORD),
            'Expected the template to be stored',
        )
        self.assertTrue(self.stored(REPLACE_RECORD), 'Expected replace to be stored')

    @browsing
    def test_patch_changes_only_the_given_setting(self, browser):
        self.patch(browser.login(), {'template': '<div>Hello</div>', 'replace': True})
        self.patch(browser, {'replace': False})

        browser.open(self.endpoint_url, headers=self.api_headers)
        self.assertEqual(
            '<div>Hello</div>',
            browser.json['template'],
            'Expected the template to stay',
        )
        self.assertFalse(browser.json['replace'], 'Expected replace to be changed')

    @browsing
    def test_patch_rejects_values_of_the_wrong_type(self, browser):
        browser.login()
        payloads = (
            {'template': 42},
            {'replace': 'yes'},
            {'template': '<div/>', 'replace': 'yes'},
        )
        for payload in payloads:
            with browser.expect_http_error(code=400):
                self.patch(browser, payload)
            self.assertIn(
                'Invalid',
                browser.json['message'],
                f'Expected the reason for: {payload}',
            )

        self.assertIsNone(
            self.stored(TEMPLATE_RECORD),
            'Expected invalid requests not to store anything',
        )
        self.assertIsNone(
            self.stored(REPLACE_RECORD),
            'Expected invalid requests not to store anything',
        )

    @browsing
    def test_patch_without_settings_is_a_bad_request(self, browser):
        browser.login()
        for payload in ({}, {'unknown': 'x'}, ['not', 'an', 'object']):
            with browser.expect_http_error(code=400):
                self.patch(browser, payload)

    @browsing
    def test_missing_content_type_is_a_bad_request(self, browser):
        with browser.expect_http_error(code=400):
            browser.login().open(
                f'{self.portal.absolute_url()}/@block-template',
                headers=self.api_headers,
            )

    @browsing
    def test_unknown_content_type_is_not_found(self, browser):
        with browser.expect_http_error(code=404):
            browser.login().open(
                f'{self.portal.absolute_url()}/@block-template/DoesNotExist',
                headers=self.api_headers,
            )

    @browsing
    def test_anonymous_can_neither_read_nor_change_the_template(self, browser):
        logout()
        transaction.commit()

        with browser.expect_unauthorized():
            browser.open(self.endpoint_url, headers=self.api_headers)
        with browser.expect_unauthorized():
            self.patch(browser, {'template': '<div>Hello</div>'})
