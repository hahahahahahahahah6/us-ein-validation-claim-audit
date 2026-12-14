"""Exact documentation wordings and generic call names."""
EINVALIDATION = (
    'validate ein', 'validates ein', 'validating ein', 'ein validation',
    'ein validator', 'ein validation check', 'check ein', 'checks ein',
    'checking ein', 'ein check', 'ein checker', 'verify ein',
    'verifies ein', 'verifying ein', 'ein verification', 'ein is valid',
    'ein is invalid', 'valid ein', 'invalid ein', 'ein validity',
    'ein format validation', 'validate ein format', 'is valid ein', 'is ein valid',
    'ein format check', 'check ein format', 'validate ein value', 'ein value validation',
    'validate ein number', 'validates ein number', 'validating ein number', 'ein number validation',
    'ein number validator', 'check ein number', 'ein number check', 'verify ein number',
    'ein number verification', 'valid ein number', 'ein number is valid', 'ein number validity',
    'validate us ein', 'us ein validation', 'check us ein', 'verify us ein',
    'us ein verification', 'validate employer identification number', 'employer identification number validation', 'check employer identification number',
    'verify employer identification number', 'employer identification number verification',
)
NOEINVALIDATION = (
    'no ein validation', 'does not validate ein', 'no ein validator', 'no ein validation check',
    'does not support ein validation', 'without ein validation', 'ein validation not supported', 'ein validation not available',
    'cannot validate ein', 'cannot check ein', 'does not check ein', 'no ein check',
    'does not verify ein', 'no ein verification', 'ein validation not implemented', 'does not validate ein format',
    'does not check ein format', 'no ein format validation', 'cannot verify ein', 'no ein number validation',
    'does not validate ein number', 'no us ein validation', 'does not validate us ein', 'does not validate ein value',
)
GENERIC_NAMES = (
    'validate_ein', 'validates_ein', 'ein_validation', 'ein_validator',
    'check_ein', 'ein_check', 'ein_checker', 'verify_ein',
    'ein_verification', 'is_valid_ein', 'ein_is_valid', 'ein_validity',
    'validate_ein_format', 'ein_format_validation', 'validate_ein_number', 'ein_number_validation',
    'check_ein_number', 'ein_number_check', 'validate_us_ein', 'check_us_ein',
    'validate_employer_identification_number', 'check_employer_identification_number', 'verify_employer_identification_number', 'is_valid_us_ein',
)
README_PROSE_BAN = EINVALIDATION + NOEINVALIDATION
