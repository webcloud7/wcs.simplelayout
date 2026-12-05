from plone import api
from plone.protect.interfaces import IDisableCSRFProtection
from plone.restapi.deserializer import json_body
from plone.restapi.exceptions import DeserializationError
from wcs.simplelayout.browser.dexterity.row_configuration import get_row_schema
from wcs.simplelayout.browser.dexterity.row_configuration import normalize_row_schema
from wcs.simplelayout.browser.dexterity.row_configuration import set_row_schema
from wcs.simplelayout.restapi.content_type import ContentTypeService
from zExceptions import BadRequest
from zope.i18n import translate
from zope.interface import alsoProvides


class RowConfigurationService(ContentTypeService):
    """Row schema (supermodel XML) of a content type:
    ``@row-configuration/<portal_type>``.
    """

    service_name = '@row-configuration'


class RowConfigurationGet(RowConfigurationService):

    def reply(self):
        portal_type = self.portal_type
        return {
            '@id': f'{api.portal.get().absolute_url()}/@row-configuration/{portal_type}',
            'portal_type': portal_type,
            'schema': get_row_schema(portal_type),
        }


class RowConfigurationPatch(RowConfigurationService):

    def reply(self):
        alsoProvides(self.request, IDisableCSRFProtection)
        portal_type = self.portal_type
        try:
            schema_xml = json_body(self.request).get('schema')
        except DeserializationError as error:
            raise BadRequest(str(error))
        if not schema_xml or not isinstance(schema_xml, str):
            raise BadRequest('Expected "schema" (supermodel XML)')
        try:
            set_row_schema(portal_type, normalize_row_schema(schema_xml))
        except ValueError as error:
            raise BadRequest(translate(error.args[0], context=self.request))
        return self.reply_no_content()
