-- Frozen legacy metadata only; no original user/financial records.
CREATE TABLE administrators (
	admin_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	staff_id VARCHAR NOT NULL, 
	position VARCHAR NOT NULL, 
	PRIMARY KEY (admin_id), 
	FOREIGN KEY(user_id) REFERENCES users (user_id) ON DELETE CASCADE
);

CREATE TABLE disbursements (
	disbursement_id INTEGER NOT NULL, 
	request_id INTEGER NOT NULL, 
	admin_id INTEGER, 
	recipient_type VARCHAR NOT NULL, 
	recipient_name VARCHAR NOT NULL, 
	amount_disbursed FLOAT NOT NULL, 
	payment_reference VARCHAR NOT NULL, 
	evidence_file VARCHAR, 
	disbursement_status VARCHAR, 
	disbursement_notes TEXT, 
	disbursed_at DATETIME, 
	PRIMARY KEY (disbursement_id), 
	FOREIGN KEY(request_id) REFERENCES fundraising_requests (request_id) ON DELETE CASCADE, 
	FOREIGN KEY(admin_id) REFERENCES administrators (admin_id) ON DELETE SET NULL
);

CREATE TABLE donation_accounts (
	account_id INTEGER NOT NULL, 
	admin_id INTEGER NOT NULL, 
	bank_name VARCHAR NOT NULL, 
	account_name VARCHAR NOT NULL, 
	account_number VARCHAR NOT NULL, 
	payment_instruction TEXT NOT NULL, 
	status VARCHAR, 
	updated_at DATETIME, 
	PRIMARY KEY (account_id), 
	FOREIGN KEY(admin_id) REFERENCES administrators (admin_id)
);

CREATE TABLE donation_records (
	donation_id INTEGER NOT NULL, 
	donor_id INTEGER NOT NULL, 
	request_id INTEGER NOT NULL, 
	amount FLOAT NOT NULL, 
	transaction_reference VARCHAR NOT NULL, 
	proof_file VARCHAR, 
	donation_date DATETIME, 
	verification_status VARCHAR, 
	verified_by INTEGER, 
	verified_at DATETIME, 
	PRIMARY KEY (donation_id), 
	FOREIGN KEY(donor_id) REFERENCES donors (donor_id), 
	FOREIGN KEY(request_id) REFERENCES fundraising_requests (request_id) ON DELETE CASCADE, 
	FOREIGN KEY(verified_by) REFERENCES administrators (admin_id)
);

CREATE TABLE donors (
	donor_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	donor_type VARCHAR, 
	organization_name VARCHAR, 
	address VARCHAR, 
	PRIMARY KEY (donor_id), 
	FOREIGN KEY(user_id) REFERENCES users (user_id) ON DELETE CASCADE
);

CREATE TABLE fundraising_requests (
	request_id INTEGER NOT NULL, 
	student_id INTEGER NOT NULL, 
	title VARCHAR NOT NULL, 
	description TEXT NOT NULL, 
	amount_needed FLOAT NOT NULL, 
	amount_raised FLOAT, 
	purpose VARCHAR NOT NULL, 
	status VARCHAR, 
	reason_for_request TEXT NOT NULL, 
	urgency_level VARCHAR NOT NULL, 
	student_bank_name VARCHAR, 
	student_account_name VARCHAR, 
	student_account_number VARCHAR, 
	parent_or_guardian_occupation VARCHAR NOT NULL, 
	previous_support_received VARCHAR NOT NULL, 
	supporting_statement TEXT NOT NULL, 
	admin_decision_reason TEXT, 
	date_submitted DATETIME, 
	PRIMARY KEY (request_id), 
	FOREIGN KEY(student_id) REFERENCES students (student_id) ON DELETE CASCADE
);

CREATE TABLE notifications (
	notification_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	title VARCHAR NOT NULL, 
	message TEXT NOT NULL, 
	is_read BOOLEAN, 
	created_at DATETIME, 
	PRIMARY KEY (notification_id), 
	FOREIGN KEY(user_id) REFERENCES users (user_id) ON DELETE CASCADE
);

CREATE TABLE reports (
	report_id INTEGER NOT NULL, 
	admin_id INTEGER NOT NULL, 
	report_type VARCHAR NOT NULL, 
	report_description TEXT NOT NULL, 
	date_generated DATETIME, 
	PRIMARY KEY (report_id), 
	FOREIGN KEY(admin_id) REFERENCES administrators (admin_id)
);

CREATE TABLE students (
	student_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	matric_number VARCHAR NOT NULL, 
	department VARCHAR NOT NULL, 
	faculty VARCHAR NOT NULL, 
	level VARCHAR NOT NULL, 
	student_status VARCHAR, 
	PRIMARY KEY (student_id), 
	FOREIGN KEY(user_id) REFERENCES users (user_id) ON DELETE CASCADE
);

CREATE TABLE users (
	user_id INTEGER NOT NULL, 
	full_name VARCHAR NOT NULL, 
	email VARCHAR NOT NULL, 
	phone_number VARCHAR NOT NULL, 
	password_hash VARCHAR NOT NULL, 
	role VARCHAR NOT NULL, 
	created_at DATETIME, 
	PRIMARY KEY (user_id)
);

CREATE TABLE verification_checklists (
	checklist_id INTEGER NOT NULL, 
	request_id INTEGER NOT NULL, 
	admin_id INTEGER, 
	student_identity_confirmed BOOLEAN, 
	matric_number_confirmed BOOLEAN, 
	department_faculty_confirmed BOOLEAN, 
	documents_reviewed BOOLEAN, 
	financial_need_confirmed BOOLEAN, 
	requested_amount_reasonable BOOLEAN, 
	duplicate_support_checked BOOLEAN, 
	decision_recorded BOOLEAN, 
	reviewed_at DATETIME, 
	PRIMARY KEY (checklist_id), 
	FOREIGN KEY(request_id) REFERENCES fundraising_requests (request_id) ON DELETE CASCADE, 
	FOREIGN KEY(admin_id) REFERENCES administrators (admin_id) ON DELETE SET NULL
);

CREATE TABLE verification_documents (
	document_id INTEGER NOT NULL, 
	request_id INTEGER NOT NULL, 
	document_type VARCHAR NOT NULL, 
	file_path VARCHAR NOT NULL, 
	upload_date DATETIME, 
	PRIMARY KEY (document_id), 
	FOREIGN KEY(request_id) REFERENCES fundraising_requests (request_id) ON DELETE CASCADE
);

CREATE INDEX ix_administrators_admin_id ON administrators (admin_id);

CREATE UNIQUE INDEX ix_administrators_staff_id ON administrators (staff_id);

CREATE INDEX ix_disbursements_disbursement_id ON disbursements (disbursement_id);

CREATE INDEX ix_donation_accounts_account_id ON donation_accounts (account_id);

CREATE INDEX ix_donation_records_donation_id ON donation_records (donation_id);

CREATE UNIQUE INDEX ix_donation_records_transaction_reference ON donation_records (transaction_reference);

CREATE INDEX ix_donors_donor_id ON donors (donor_id);

CREATE INDEX ix_fundraising_requests_request_id ON fundraising_requests (request_id);

CREATE INDEX ix_notifications_notification_id ON notifications (notification_id);

CREATE INDEX ix_reports_report_id ON reports (report_id);

CREATE UNIQUE INDEX ix_students_matric_number ON students (matric_number);

CREATE INDEX ix_students_student_id ON students (student_id);

CREATE UNIQUE INDEX ix_users_email ON users (email);

CREATE INDEX ix_users_user_id ON users (user_id);

CREATE INDEX ix_verification_checklists_checklist_id ON verification_checklists (checklist_id);

CREATE INDEX ix_verification_documents_document_id ON verification_documents (document_id);
