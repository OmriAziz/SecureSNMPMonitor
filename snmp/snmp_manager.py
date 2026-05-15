import asyncio
from pysnmp.hlapi.v3arch.asyncio import *
from .oid_library import OIDLibrary

class SNMPManager:
    def __init__(self, ip, version='v2c', community='public', user='', auth_key='', priv_key=''):
        self.ip = ip
        self.version = version
        self.community = community
        self.user = user
        self.auth_key = auth_key
        self.priv_key = priv_key
        self.port = 161
        self.engine = SnmpEngine()

    def _get_auth_data(self):
        if self.version == 'v2c':
            return CommunityData(self.community, mpModel=1)
        elif self.version == 'v3':
            return UsmUserData(
                self.user,
                authKey=self.auth_key if self.auth_key else None,
                privKey=self.priv_key if self.priv_key else None,
                authProtocol=usmHMACSHAAuthProtocol if self.auth_key else usmNoAuthProtocol,
                privProtocol=usmAesCfb128Protocol if self.priv_key else usmNoPrivProtocol
            )
        else:
            raise ValueError(f"Unsupported SNMP version: {self.version}")

    def init_engine(self):
        self.engine = SnmpEngine()

    async def get_async(self, oid: str):
        if not hasattr(self, 'engine'):
            self.engine = SnmpEngine()
            
        target = await UdpTransportTarget.create((self.ip, self.port), timeout=2.0, retries=2)
        errorIndication, errorStatus, errorIndex, varBinds = await get_cmd(
            self.engine,
            self._get_auth_data(),
            target,
            ContextData(),
            ObjectType(ObjectIdentity(oid))
        )

        if errorIndication:
            return None, str(errorIndication)
        elif errorStatus:
            return None, f'{errorStatus.prettyPrint()} at {errorIndex and varBinds[int(errorIndex) - 1][0] or "?"}'
        else:
            for varBind in varBinds:
                return varBind[1].prettyPrint(), None

    async def get_system_info(self):
        sys_info = {}
        for key, oid in [('sysName', OIDLibrary.SYS_NAME), 
                         ('sysDescr', OIDLibrary.SYS_DESCR), 
                         ('sysUpTime', OIDLibrary.SYS_UPTIME)]:
            val, err = await self.get_async(oid)
            if not err:
                sys_info[key] = val
        return sys_info