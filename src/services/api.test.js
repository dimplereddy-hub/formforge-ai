import api, { deleteRecord, extractData, getHistory, uploadFile } from './api';

describe('API service', () => {
  it('configures the API client', () => {
    expect(api.defaults.baseURL).toBe('/api');
    expect(api.defaults.timeout).toBe(12000);
  });

  it('uploads a file and returns a record', async () => {
    const response = await uploadFile({ name: 'sample.pdf', type: 'application/pdf' });

    expect(response.data.fileName).toBe('sample.pdf');
    expect(response.data.fileType).toBe('application/pdf');
    expect(response.data.status).toBe('Processed');
  });

  it('extracts OCR text from a file', async () => {
    const response = await extractData({ name: 'sample.png', type: 'image/png' });

    expect(response.data.ocrText).toContain('Name:');
    expect(response.data.data.email).toContain('@');
  });

  it('returns history records', async () => {
    const response = await getHistory();

    expect(response.data).toHaveLength(3);
    expect(response.data[0].id).toMatch(/^FF-/);
  });

  it('deletes a record', async () => {
    const response = await deleteRecord('FF-1');

    expect(response.data).toEqual({ success: true, id: 'FF-1' });
  });
});
