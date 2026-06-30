import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  timeout: 12000,
});

const mockRecord = {
  id: 'FF-260628-001',
  fileName: 'patient-intake-form.png',
  uploadedAt: '2026-06-28 10:42',
  status: 'Processed',
  confidence: 94,
  data: {
    name: 'John Doe',
    phone: '9876543210',
    email: 'john@gmail.com',
    address: 'Hyderabad',
    date: '2026-06-28',
    department: 'General Medicine',
    recordType: 'Patient intake',
  },
};

const wait = (payload, delay = 850) =>
  new Promise((resolve) => {
    globalThis.setTimeout(() => resolve({ data: payload }), delay);
  });

export async function uploadFile(file) {
  const payload = {
    ...mockRecord,
    id: `FF-${Date.now().toString().slice(-8)}`,
    fileName: file?.name || mockRecord.fileName,
    fileType: file?.type || 'image/png',
    uploadedAt: new Date().toLocaleString('en-IN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
    }),
  };

  return wait(payload, 900);
}

export async function extractData(file) {
  const upload = await uploadFile(file);

  return wait(
    {
      ...upload.data,
      ocrText:
        'Name: John Doe\nPhone: 9876543210\nEmail: john@gmail.com\nAddress: Hyderabad\nDate: 2026-06-28\nNotes: Offline OCR extraction completed with local CPU inference.',
    },
    900
  );
}

export async function getHistory() {
  return wait([
    mockRecord,
    {
      ...mockRecord,
      id: 'FF-260627-014',
      fileName: 'admission-form.pdf',
      uploadedAt: '2026-06-27 16:18',
      confidence: 89,
      data: {
        ...mockRecord.data,
        name: 'Asha Rao',
        email: 'asha.rao@gmail.com',
        recordType: 'Admission form',
      },
    },
    {
      ...mockRecord,
      id: 'FF-260626-022',
      fileName: 'loan-application.jpg',
      uploadedAt: '2026-06-26 09:05',
      confidence: 91,
      data: {
        ...mockRecord.data,
        name: 'Rahul Mehta',
        address: 'Bengaluru',
        recordType: 'Loan application',
      },
    },
  ]);
}

export async function deleteRecord(id) {
  return wait({ success: true, id }, 450);
}

export default api;
