class OIDLibrary:
    # System OIDs
    SYS_NAME = '1.3.6.1.2.1.1.5.0'
    SYS_DESCR = '1.3.6.1.2.1.1.1.0'
    SYS_UPTIME = '1.3.6.1.2.1.1.3.0'
    SYS_CONTACT = '1.3.6.1.2.1.1.4.0'
    SYS_LOCATION = '1.3.6.1.2.1.1.6.0'

    # Interface OIDs
    IF_NUMBER = '1.3.6.1.2.1.2.1.0'
    IF_TABLE = '1.3.6.1.2.1.2.2'
    IF_DESCR = '1.3.6.1.2.1.2.2.1.2'
    IF_STATUS = '1.3.6.1.2.1.2.2.1.8' # OperStatus: 1=up, 2=down
    IF_IN_OCTETS = '1.3.6.1.2.1.2.2.1.10'
    IF_OUT_OCTETS = '1.3.6.1.2.1.2.2.1.16'

    # Cisco Specific OIDs (for example, standard Host-Resources CPU/Mem, or Cisco specific)
    # Generic Host Resources (Standard)
    HR_PROCESSOR_LOAD = '1.3.6.1.2.1.25.3.3.1.2'
    
    # Cisco specific CPU (cpmCPUTotal5minRev)
    CISCO_CPU_5MIN = '1.3.6.1.4.1.9.9.109.1.1.1.1.5.1'
    
    # Cisco specific Memory (ciscoMemoryPoolFree / Used)
    # Or just use Generic Host resources for Memory
    HR_STORAGE_TABLE = '1.3.6.1.2.1.25.2.3'

    @classmethod
    def get_oid_name(cls, oid: str) -> str:
        for attr_name, attr_value in cls.__dict__.items():
            if attr_value == oid:
                return attr_name
        return oid
