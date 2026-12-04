-- SPDX-License-Identifier: Apache-2.0
-- Skip per-row FTS and term_stats while lexical_batch.deferred=1.
-- Rebuild raw FTS only when title, text, or tombstoned change.
CREATE TABLE lexical_batch(deferred INTEGER NOT NULL);
INSERT INTO lexical_batch(deferred) VALUES (0);

DROP TRIGGER IF EXISTS records_ai;
DROP TRIGGER IF EXISTS records_ad;
DROP TRIGGER IF EXISTS records_au;
DROP TRIGGER IF EXISTS record_terms_ai;
DROP TRIGGER IF EXISTS record_terms_ad;

CREATE TRIGGER record_terms_ai AFTER INSERT ON record_terms
WHEN (SELECT deferred FROM lexical_batch)=0 BEGIN
  INSERT INTO term_stats(term, df) VALUES (new.term, 1)
    ON CONFLICT(term) DO UPDATE SET df=df+1;
END;

CREATE TRIGGER record_terms_ad AFTER DELETE ON record_terms
WHEN (SELECT deferred FROM lexical_batch)=0 BEGIN
  UPDATE term_stats SET df=df-1 WHERE term=old.term;
  DELETE FROM term_stats WHERE term=old.term AND df=0;
END;

CREATE TRIGGER records_ai AFTER INSERT ON records
WHEN (SELECT deferred FROM lexical_batch)=0 BEGIN
  INSERT INTO records_fts(rowid, title, text) VALUES (new.id, new.title, new.text);
  INSERT INTO records_card_fts(rowid, norm_text) VALUES (new.id, new.norm_text);
  INSERT INTO record_terms(record_id, term)
    SELECT DISTINCT new.id, term FROM records_vocab
    WHERE doc=new.id AND col IN ('title', 'text') AND new.tombstoned=0;
  UPDATE meta SET value=CAST(value AS INTEGER)+(new.tombstoned=0) WHERE key='record_count';
END;

CREATE TRIGGER records_ad AFTER DELETE ON records
WHEN (SELECT deferred FROM lexical_batch)=0 BEGIN
  DELETE FROM record_terms WHERE record_id=old.id;
  INSERT INTO records_fts(records_fts, rowid, title, text)
    VALUES ('delete', old.id, old.title, old.text);
  INSERT INTO records_card_fts(records_card_fts, rowid, norm_text)
    VALUES ('delete', old.id, old.norm_text);
  UPDATE meta SET value=CAST(value AS INTEGER)-(old.tombstoned=0) WHERE key='record_count';
END;

CREATE TRIGGER records_au_raw AFTER UPDATE OF title, text, tombstoned ON records
WHEN (SELECT deferred FROM lexical_batch)=0
 AND (old.title IS NOT new.title OR old.text IS NOT new.text
      OR old.tombstoned IS NOT new.tombstoned) BEGIN
  DELETE FROM record_terms WHERE record_id=old.id;
  INSERT INTO records_fts(records_fts, rowid, title, text)
    VALUES ('delete', old.id, old.title, old.text);
  INSERT INTO records_fts(rowid, title, text) VALUES (new.id, new.title, new.text);
  INSERT INTO record_terms(record_id, term)
    SELECT DISTINCT new.id, term FROM records_vocab
    WHERE doc=new.id AND col IN ('title', 'text') AND new.tombstoned=0;
  UPDATE meta SET value=CAST(value AS INTEGER)+(new.tombstoned=0)-(old.tombstoned=0)
    WHERE key='record_count';
END;

CREATE TRIGGER records_au_card AFTER UPDATE OF norm_text ON records
WHEN (SELECT deferred FROM lexical_batch)=0
 AND (old.norm_text IS NOT new.norm_text) BEGIN
  INSERT INTO records_card_fts(records_card_fts, rowid, norm_text)
    VALUES ('delete', old.id, old.norm_text);
  INSERT INTO records_card_fts(rowid, norm_text) VALUES (new.id, new.norm_text);
END;
