import random
from typing import Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse


class Account:
    def __init__(self, login):
        self.storage: "Optional[IAccountDataSource]" = None
        self.login = login
        self._private_key: list[str] = [""] * 256
        self.active_session: Optional[int] = None

        r = random.Random(hash(login))
        for i in range(len(self._private_key)):
            self._private_key[i] = f"{r.getrandbits(64)} {r.random()}"

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> Optional[int]:
        return self.active_session

    def withdraw(self, amount):
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.withdraw(self.login, self.active_session, amount)

        op = OperationResponse
        errors = {
            op.CONNECTION_ERROR: op.CONNECTION_ERROR_RESPONSE,
            op.INCORRECT_SESSION: op.INCORRECT_SESSION_RESPONSE,
            op.NOT_LOGGED: op.NOT_LOGGED_RESPONSE,
        }

        if response.code in errors:
            return errors[response.code]

        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response

        if response.code in (
            OperationResponse.NO_MONEY,
            OperationResponse.SUCCEED,
        ) and isinstance(response.body, float):
            return OperationResponse(response.code, response.body)

        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def deposit(self, amount):
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.deposit(self.login, self.active_session, amount)

        if response.code == OperationResponse.CONNECTION_ERROR:
            return OperationResponse.CONNECTION_ERROR_RESPONSE

        if response.code == OperationResponse.NOT_LOGGED:
            return OperationResponse.NOT_LOGGED_RESPONSE

        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response

        if response.code == OperationResponse.SUCCEED and isinstance(
            response.body, float
        ):
            return OperationResponse(OperationResponse.SUCCEED, response.body)

        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def get_balance(self):
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.get_balance(self.login, self.active_session)

        op = OperationResponse
        errors = {
            op.CONNECTION_ERROR: op.CONNECTION_ERROR_RESPONSE,
            op.NOT_LOGGED: op.NOT_LOGGED_RESPONSE,
        }

        if response.code in errors:
            return errors[response.code]

        if response.code == OperationResponse.INCORRECT_SESSION:
            return OperationResponse(OperationResponse.INCORRECT_SESSION)

        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response

        if response.code == OperationResponse.SUCCEED and isinstance(
            response.body, float
        ):
            return OperationResponse(OperationResponse.SUCCEED, response.body)

        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def init_data_storage(self, accounts_data):
        self.storage = accounts_data
