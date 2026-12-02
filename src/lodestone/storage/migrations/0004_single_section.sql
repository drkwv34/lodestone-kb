-- SPDX-License-Identifier: Apache-2.0
-- Keep existing indexes searchable; mark docs that still have a single
-- duplicate section child so the next versioned sync can drop it.
UPDATE records SET derived_state='pending'
WHERE parent_id IS NULL
  AND kind='doc'
  AND tombstoned=0
  AND id IN (
    SELECT parent_id FROM records
    WHERE kind='section' AND parent_id IS NOT NULL AND tombstoned=0
    GROUP BY parent_id
    HAVING count(*) = 1
  );
