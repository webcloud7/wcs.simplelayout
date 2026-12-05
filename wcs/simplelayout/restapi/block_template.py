from plone import api
from plone.protect.interfaces import IDisableCSRFProtection
from plone.restapi.deserializer import json_body
from plone.restapi.exceptions import DeserializationError
from wcs.simplelayout.browser.dexterity.block_template import BLOCK_TEMPLATE_SETTINGS
from wcs.simplelayout.browser.dexterity.block_template import get_block_template
from wcs.simplelayout.browser.dexterity.block_template import set_block_template
from wcs.simplelayout.restapi.content_type import ContentTypeService
from zExceptions import BadRequest
from zope.interface import alsoProvides
from zope.schema.interfaces import ValidationError


class BlockTemplateService(ContentTypeService):
    """Custom block template of a content type:
    ``@block-template/<portal_type>``.
    """

    service_name = '@block-template'


class BlockTemplateGet(BlockTemplateService):

    def reply(self):
        portal_type = self.portal_type
        result = {
            '@id': f'{api.portal.get().absolute_url()}/@block-template/{portal_type}',
            'portal_type': portal_type,
        }
        for name in BLOCK_TEMPLATE_SETTINGS:
            result[name] = get_block_template(portal_type, name)
        return result


class BlockTemplatePatch(BlockTemplateService):

    def reply(self):
        alsoProvides(self.request, IDisableCSRFProtection)
        portal_type = self.portal_type
        try:
            data = json_body(self.request)
        except DeserializationError as error:
            raise BadRequest(str(error))
        if not data or set(data) - set(BLOCK_TEMPLATE_SETTINGS):
            raise BadRequest('Expected "template" (text) and/or "replace" (boolean)')
        for name, value in data.items():
            try:
                set_block_template(portal_type, name, value)
            except ValidationError as error:
                raise BadRequest(f'Invalid "{name}": {error.doc()}')
        return self.reply_no_content()
