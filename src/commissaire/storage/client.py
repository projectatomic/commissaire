# Copyright (C) 2016  Red Hat, Inc
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

from commissaire.bus import RemoteProcedureCallError
from commissaire.models import ValidationError


class StorageClient:
    """
    Convenience API for talking to the storage service.
    """

    def __init__(self, bus_mixin):
        """
        Creates a new StorageClient.

        :param bus_mixin: An object that includes the BusMixin API
        :type bus_mixin: commissaire.bus.BusMixin
        """
        self.bus_mixin = bus_mixin

    def get(self, model_instance):
        """
        Issues a "storage.get" request over the bus using identifying
        data from the model instance and returns a new model instance
        from the response data.

        :param model_instance: Model instance with identifying data
        :type model_instance: commissaire.models.Model
        :returns: A new model instance with stored data
        :rtype: commissaire.models.Model
        :raises: commissaire.bus.RemoteProcedureCallError
        """
        try:
            params = {
                'model_type_name': model_instance.__class__.__name__,
                'model_json_data': model_instance.to_dict()
            }
            response = self.bus_mixin.request('storage.get', params=params)
            return model_instance.__class__.new(**response['result'])
        except RemoteProcedureCallError as error:
            self.bus_mixin.logger.error(
                '{}: Unable to get {} "{}": {}'.format(
                    self.bus_mixin.__class__.__name__,
                    model_instance.__class__.__name__,
                    model_instance.primary_key, error))
            raise error

    def save(self, model_instance):
        """
        Issues a "storage.save" request over the bus using data from
        the model instance and returns a new model instance from the
        response data.  The model instance is validated prior to the
        remote procedure call.

        :param model_instance: Model instance with data to save
        :type model_instance: commissaire.models.Model
        :returns: A new model instance with all saved fields
        :rtype: commissaire.models.Model
        :raises: commissaire.bus.RemoteProcedureCallError,
                 commissaire.models.ValidationError
        """
        try:
            model_instance._validate()
            params = {
                'model_type_name': model_instance.__class__.__name__,
                'model_json_data': model_instance.to_dict()
            }
            response = self.bus_mixin.request('storage.save', params=params)
            return model_instance.__class__.new(**response['result'])
        except (RemoteProcedureCallError, ValidationError) as error:
            self.bus_mixin.logger.error(
                '{}: Unable to save {} "{}": {}'.format(
                    self.bus_mixin.__class__.__name__,
                    model_instance.__class__.__name__,
                    model_instance.primary_key, error))
            raise error

    def delete(self, model_instance):
        """
        Issues a "storage.delete" request over the bus using identifying
        data from the model instance.

        :param model_instance: Model instance with identifying data
        :type model_instance: commissaire.models.Model
        :raises: commissaire.bus.RemoteProcedureCallError
        """
        try:
            params = {
                'model_type_name': model_instance.__class__.__name__,
                'model_json_data': model_instance.to_dict()
            }
            self.bus_mixin.request('storage.delete', params=params)
        except RemoteProcedureCallError as error:
            self.bus_mixin.logger.error(
                '{}: Unable to delete {} "{}": {}'.format(
                    self.bus_mixin.__class__.__name__,
                    model_instance.__class__.__name__,
                    model_instance.primary_key, error))
            raise error
