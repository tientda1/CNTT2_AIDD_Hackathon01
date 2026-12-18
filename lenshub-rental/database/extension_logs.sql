-- Optional explicit migration; Hibernate ddl-auto=update also creates this table.
USE lenshub_db;
CREATE TABLE IF NOT EXISTS extension_logs (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  rental_id BIGINT NOT NULL,
  old_end_date DATE NOT NULL,
  new_end_date DATE NOT NULL,
  added_days INT NOT NULL,
  fee INT NOT NULL,
  created_at DATE NOT NULL,
  INDEX idx_extension_rental (rental_id),
  CONSTRAINT fk_extension_rental FOREIGN KEY (rental_id) REFERENCES rentals(id)
);
