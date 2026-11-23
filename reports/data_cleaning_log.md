
# Data Cleaning Log – Internet Shutdown Field

## Dataset
India Major Protest Catalogue

## Records processed
217

## Original field
internet_shutdown

## New field
internet_shutdown_clean

## Cleaning technique
Rule-based classification using the meaning
of the original text values.

## Results

| Classification | Records |
|---|---:|
| No shutdown reported | 126 |
| Unknown | 67 |
| Yes | 22 |
| Other communication restriction | 1 |
| Not protest-related | 1 |
| Needs review | 0 |
| Total | 217 |

## Cleaning decisions
1. Original values were preserved.
2. Missing and insufficiently sourced values
   were classified as Unknown.
3. Explicitly reported absence was classified
   as No shutdown reported.
4. SMS/MMS restrictions were separated from
   internet shutdowns.
5. Shutdowns unrelated to protests were
   excluded from protest-related shutdown counts.
6. No original records were deleted.

## Limitation
These classifications reflect information in
the curated catalogue and its consulted sources.
They do not establish the complete number of
internet shutdowns in India.
