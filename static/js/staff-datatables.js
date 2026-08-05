(function (window, $) {
  'use strict';

  if (!$ || !$.fn.DataTable) return;

  window.initStaffDataTable = function (selector, options) {
    options = options || {};
    var statusColumn = options.statusColumn;
    var statusOptions = options.statusOptions || [];
    var userInitComplete = options.initComplete;

    var config = $.extend({}, options);
    delete config.statusColumn;
    delete config.statusOptions;

    config.initComplete = function () {
      var api = this.api();

      if (statusColumn !== undefined && statusOptions.length) {
        var filterEl = $(api.table().container()).find('.dataTables_filter');
        filterEl.addClass('staff-dt-controls');

        var select = $('<select class="form-select form-select-sm staff-dt-status-filter" aria-label="Filter by status"></select>');
        select.append('<option value="">All Statuses</option>');
        statusOptions.forEach(function (opt) {
          select.append(
            $('<option></option>').attr('value', opt.value).text(opt.label)
          );
        });
        filterEl.prepend(select);

        function applyStatusFilter(value) {
          api.column(statusColumn).search(value || '', false, false).draw();
        }

        select.on('change', function () {
          applyStatusFilter(this.value);
        });

        var urlKey = new URLSearchParams(window.location.search).get('status');
        if (urlKey) {
          var match = statusOptions.find(function (o) {
            return o.key === urlKey;
          });
          if (match) {
            select.val(match.value);
            applyStatusFilter(match.value);
          }
        }
      }

      if (typeof userInitComplete === 'function') {
        userInitComplete.call(this);
      }
    };

    return $(selector).DataTable(config);
  };
})(window, window.jQuery);
