from odoo import models, fields, api
import logging

_logger = logging.getLogger(__name__)


class MirrorPermissions(models.TransientModel):
    _name = "mirror_permissions.mirror_permissions"
    _description = "mirror_permissions.mirror_permissions"

    base_user_id = fields.Many2one(
        "res.users",
        string="Reference User",
        required=True,
        help="Select the user whose permissions and access groups will be used as the template.",
    )

    target_user_ids = fields.Many2many(
        "res.users",
        string="Users",
        required=True,
        help="Select the users who will receive the permissions and access groups defined in this wizard.",
    )

    group_ids = fields.Many2many(
        "res.groups",
        string="Groups",
        help="Access groups to be assigned to the selected users.",
    )

    @api.onchange("base_user_id")
    def _onchange_base_user(self):
        if self.base_user_id:
            self.group_ids = self.base_user_id.group_ids
        else:
            self.group_ids = False

    def action_apply_groups(self):
        for wizard in self:
            if not wizard.group_ids or not wizard.target_user_ids:
                continue

            target_group_ids = wizard.group_ids.ids

            for user in wizard.target_user_ids:
                _logger.warning("USER: %s", user.name)
                _logger.warning("APPLY GROUPS: %s", wizard.group_ids.mapped("name"))

                user.write(
                    {
                        "group_ids": [
                            (6, 0, target_group_ids)
                        ]  # 6 replace (substituir tudo)
                    }
                )

        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "message": "Permissões aplicadas com sucesso.",
                "type": "success",
                "stycky": False,
            },
        }
