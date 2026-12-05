from plone.dexterity.interfaces import IDexterityFTI
from plone.restapi.services import Service
from zExceptions import BadRequest
from zExceptions import NotFound
from zope.component import queryUtility
from zope.interface import implementer
from zope.publisher.interfaces import IPublishTraverse


@implementer(IPublishTraverse)
class ContentTypeService(Service):
    """Settings of a content type: ``<service_name>/<portal_type>``."""

    service_name = None

    def __init__(self, context, request):
        super().__init__(context, request)
        self.params = []

    def publishTraverse(self, request, name):
        self.params.append(name)
        return self

    @property
    def portal_type(self):
        if len(self.params) != 1:
            raise BadRequest(
                f'Expected the content type: {self.service_name}/<portal_type>')
        portal_type = self.params[0]
        if queryUtility(IDexterityFTI, name=portal_type) is None:
            raise NotFound(f'Unknown content type: {portal_type}')
        return portal_type
