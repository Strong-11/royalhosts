/**
 * Rich text editor for event description (upload & edit forms)
 */
document.addEventListener('DOMContentLoaded', function () {
  const descriptionField = document.querySelector('#id_description');
  if (!descriptionField || typeof tinymce === 'undefined') return;

  const form = descriptionField.closest('form');

  tinymce.init({
    selector: '#id_description',
    height: 420,
    menubar: 'file edit view insert format tools table',
    plugins: [
      'advlist', 'autolink', 'lists', 'link', 'charmap', 'preview',
      'searchreplace', 'visualblocks', 'code', 'fullscreen',
      'insertdatetime', 'table', 'wordcount'
    ],
    toolbar:
      'undo redo | blocks fontfamily fontsize | ' +
      'bold italic underline strikethrough | forecolor backcolor | ' +
      'alignleft aligncenter alignright alignjustify | ' +
      'bullist numlist outdent indent | link table | removeformat code fullscreen',
    font_family_formats:
      'Arial=arial,helvetica,sans-serif;' +
      'Georgia=georgia,palatino,serif;' +
      'Times New Roman=times new roman,times,serif;' +
      'Montserrat=Montserrat,sans-serif;' +
      'Playfair Display=Playfair Display,serif',
    fontsize_formats: '10px 12px 14px 16px 18px 24px 36px',
    block_formats: 'Paragraph=p; Heading 1=h1; Heading 2=h2; Heading 3=h3',
    branding: false,
    promotion: false,
    statusbar: true,
    content_style:
      'body { font-family: Montserrat, sans-serif; font-size: 14px; line-height: 1.6; color: #1a1a1a; }',
    setup: function (editor) {
      editor.on('change', function () {
        editor.save();
      });
    },
  });

  if (form) {
    form.addEventListener('submit', function (e) {
      const editor = tinymce.get('id_description');
      if (!editor) return;

      editor.save();
      const plainText = editor.getContent({ format: 'text' }).trim();
      if (!plainText) {
        e.preventDefault();
        alert('Please enter an event description.');
        editor.focus();
      }
    });
  }
});
