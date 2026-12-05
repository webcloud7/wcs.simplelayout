from copy import deepcopy
from plone.app.dexterity.browser.layout import TypeFormLayout
from plone.app.dexterity.interfaces import ITypeSchemaContext
from plone.registry.field import Bool
from plone.registry.field import Text
from plone.registry.interfaces import IRegistry
from plone.registry.record import Record
from wcs.simplelayout import _
from z3c.form import field
from z3c.form import form
from zope import schema
from zope.browserpage.viewpagetemplatefile import ViewPageTemplateFile
from zope.component import adapter
from zope.component import getUtility
from zope.interface import implementer
from zope.interface import Interface


class IBlockTemplateSettings(Interface):

    replace = schema.Bool(
        title=_("Replace block representation"),
        description=_("If false (unchecked), the code will be appended to the existing block representation."),
        required=False,
        default=False,
    )

    template = schema.Text(
        title=_("VueJS Template Code"),
        required=False,
    )


# Registry field and default of each block template setting
BLOCK_TEMPLATE_SETTINGS = {
    'template': (Text, ''),
    'replace': (Bool, False),
}


def get_block_template(portal_type, name):
    """Returns a block template setting (template or replace) of a content type."""
    default = BLOCK_TEMPLATE_SETTINGS[name][1]
    return getUtility(IRegistry).get(_record_name(portal_type, name), default)


def set_block_template(portal_type, name, value):
    """Stores a block template setting of a content type, creating its
    registry record."""
    registry = getUtility(IRegistry)
    record_name = _record_name(portal_type, name)
    if record_name not in registry:
        field = BLOCK_TEMPLATE_SETTINGS[name][0]
        title = f'Custom Block template for FTI: {portal_type}'
        registry.records[record_name] = Record(field(title=title), value)
    else:
        registry[record_name] = value


def _record_name(portal_type, name):
    return f'wcs.backend.block_template.{portal_type}.{name}'


@implementer(IBlockTemplateSettings)
@adapter(ITypeSchemaContext)
class TypeBlockTemplateAdapter:
    def __init__(self, context):
        self.context = context
        self.fti = context.fti

    def _get_template(self):
        return get_block_template(self.fti.id, 'template')

    def _set_template(self, value):
        set_block_template(self.fti.id, 'template', value)

    def _get_replace(self):
        return get_block_template(self.fti.id, 'replace')

    def _set_replace(self, value):
        set_block_template(self.fti.id, 'replace', value)

    template = property(
        _get_template, _set_template
    )
    replace = property(
        _get_replace, _set_replace
    )


class BlockTemplateForm(form.EditForm):
    ignoreContext = False
    template = ViewPageTemplateFile("block_template.pt")
    label = _("Block Template")
    description = _("Change the visual representation of a Block")
    successMessage = _("Block representation updated.")
    noChangesMessage = _("No changes were made.")
    buttons = deepcopy(form.EditForm.buttons)
    buttons["apply"].title = _("Save")

    @property
    def fields(self):
        return field.Fields(IBlockTemplateSettings)

    def getContent(self):
        return TypeBlockTemplateAdapter(self.context)


class BlockTemplatePage(TypeFormLayout):
    form = BlockTemplateForm
    label = _("Block Template")
