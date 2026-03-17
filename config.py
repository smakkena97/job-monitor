JOB_TITLES = ["Data Analyst", "Business Analyst"]

# Experience filter — only keep jobs where extracted experience falls in this range
# Set MIN_YEARS=0 and MAX_YEARS=99 to disable filtering
MIN_YEARS = 0   # user edits this
MAX_YEARS = 99  # user edits this

# Location filter — set to [] to accept all locations (including remote)
# Example: LOCATIONS = ["Chicago", "Remote"] to restrict
LOCATIONS = []  # empty = open to all US locations (no filtering)

COMPANIES = [
    {"name": "Exelon", "url": "https://jobs.exeloncorp.com/careers-home"},
    {"name": "OSF",    "url": "https://www.osfcareers.org/jobs"},
    {"name": "NRG",    "url": "https://careers.nrgenergy.com/nrg/search/"},
    {"name": "DaVita", "url": "https://careers.davita.com/"},
    {"name": "AT&T",   "url": "https://www.att.jobs/"},
]
